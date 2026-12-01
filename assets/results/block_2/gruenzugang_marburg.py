#!/usr/bin/env python3
"""Berechnet REF und WHO05 mit PyQGIS aus lokalen BKG-, Zensus- und OSM-Daten."""
import argparse
import csv
from contextlib import ExitStack
import io
from pathlib import Path
import tempfile
import zipfile

from osgeo import gdal
from qgis.core import (
    Qgis, QgsApplication, QgsCoordinateReferenceSystem, QgsCoordinateTransform,
    QgsFeature, QgsField, QgsGeometry, QgsPointXY, QgsProcessingContext,
    QgsProject, QgsVectorFileWriter, QgsVectorLayer,
)
from qgis.PyQt.QtCore import QVariant
import sys

sys.path.insert(0, "/usr/share/qgis/python/plugins")
from processing.core.Processing import Processing
import processing


def layer(uri, name):
    result = QgsVectorLayer(str(uri), name, "ogr")
    if not result.isValid():
        raise RuntimeError(f"Layer {name} ließ sich nicht öffnen: {uri}")
    return result


def census_points(grid_path, extent):
    """Liest das 100-m-Raster und behält Punkte in der Bounding Box von Marburg."""
    points = QgsVectorLayer("Point?crs=EPSG:3035", "zensus_3035", "memory")
    provider = points.dataProvider()
    provider.addAttributes([QgsField("zelle_id", QVariant.String), QgsField("ew", QVariant.Int)])
    points.updateFields()
    features = []
    with ExitStack() as stack:
        if zipfile.is_zipfile(grid_path):
            archive = stack.enter_context(zipfile.ZipFile(grid_path))
            member, = [name for name in archive.namelist() if name.endswith("_100m-Gitter.csv")]
            file = stack.enter_context(io.TextIOWrapper(archive.open(member), encoding="utf-8-sig", newline=""))
        else:
            file = stack.enter_context(grid_path.open(encoding="utf-8-sig", newline=""))
        table = csv.DictReader(file, delimiter=";")
        for row in table:
            x = int(row["x_mp_100m"])
            y = int(row["y_mp_100m"])
            if not (extent.xMinimum() <= x <= extent.xMaximum()
                    and extent.yMinimum() <= y <= extent.yMaximum()):
                continue
            count = row["Einwohner"].strip()
            if not count.isascii() or not count.isdecimal():
                count = None
            feature = QgsFeature(points.fields())
            feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(x, y)))
            feature.setAttributes([row["GITTER_ID_100m"], int(count) if count else None])
            features.append(feature)
    if not features or not provider.addFeatures(features)[0]:
        raise RuntimeError("Das Zensus-100-m-Raster konnte für Marburg nicht gelesen werden.")
    points.updateExtents()
    return points


def write_package(path, layers, transform_context):
    for index, (name, source) in enumerate(layers.items()):
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "GPKG"
        options.layerName = name
        if index:
            options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
        error, message, *_ = QgsVectorFileWriter.writeAsVectorFormatV3(
            source, str(path), transform_context, options
        )
        if error != QgsVectorFileWriter.NoError:
            raise RuntimeError(f"GeoPackage-Layer {name}: {message}")


def calculate(args, temp, output):
    project = QgsProject.instance()
    ctx = QgsProcessingContext()
    ctx.setProject(project)

    def run(algorithm, **params):
        return processing.run("native:" + algorithm, {**params, "OUTPUT": "memory:"}, context=ctx)["OUTPUT"]

    def by_location(source, mask):
        return run("extractbylocation", INPUT=source, INTERSECT=mask, PREDICATE=[0])

    def join_cells(source, other, fields, prefix=""):
        return run("joinattributestable", INPUT=source, INPUT_2=other, FIELD="zelle_id", FIELD_2="zelle_id",
                   FIELDS_TO_COPY=fields, METHOD=1, DISCARD_NONMATCHING=False, PREFIX=prefix)

    def field(source, name, field_type, formula):
        return run("fieldcalculator", INPUT=source, FIELD_NAME=name, FIELD_TYPE=field_type, FORMULA=formula)

    metric = QgsCoordinateReferenceSystem("EPSG:25832")
    grid_crs = QgsCoordinateReferenceSystem("EPSG:3035")
    bkg = layer(args.bkg, "BKG")
    ags, = [name for name in bkg.fields().names() if name.lower() == "ags"]
    city = run("extractbyexpression", INPUT=bkg, EXPRESSION=f'lpad(to_string("{ags}"), 8, \'0\') = \'06534014\'')
    if not city.featureCount():
        raise RuntimeError("Im BKG-Datensatz fehlt Marburg (AGS 06534014).")
    city = run("reprojectlayer", INPUT=city, TARGET_CRS=metric)
    region = run("buffer", INPUT=city, DISTANCE=300, SEGMENTS=20, DISSOLVE=True)
    in_grid = QgsCoordinateTransform(metric, grid_crs, project)
    source = census_points(args.zensus, in_grid.transformBoundingBox(city.extent()))
    inside = by_location(source, city)
    census = run("extractbyexpression", INPUT=inside, EXPRESSION='"ew" IS NOT NULL')
    points = run("reprojectlayer", INPUT=census, TARGET_CRS=metric)
    cells = run("geometrybyexpression", INPUT=census, OUTPUT_GEOMETRY=0, EXPRESSION="bounds(buffer($geometry, 50))")
    residents = {f["zelle_id"]:f["ew"] for f in census.getFeatures()}
    if len(residents) != census.featureCount() or sum(residents.values()) <= 0:
        raise RuntimeError("Das Zensusraster hat doppelte IDs oder keinen positiven Einwohnernenner.")

    converted = temp / "osm.gpkg"
    gdal.UseExceptions()
    gdal.VectorTranslate(str(converted), str(args.osm), format="GPKG", layers=["multipolygons"])
    raw = layer(f"{converted}|layername=multipolygons", "OSM")
    raw = run("extractbyexpression", INPUT=raw, EXPRESSION='"leisure" = \'park\'')
    repaired = run("fixgeometries", INPUT=raw)
    projected = run("reprojectlayer", INPUT=repaired, TARGET_CRS=metric)
    relevant = by_location(projected, region)
    allowed = run("extractbyexpression", INPUT=relevant, EXPRESSION="""
        coalesce(nullif(attribute(@feature, 'access'), ''),
                 map_get(hstore_to_map(coalesce(attribute(@feature, 'other_tags'), '')), 'access'),
                 '') NOT IN ('no', 'private')
    """)
    parks = field(allowed, "flaeche_m2", 0, "area($geometry)")
    if not parks.featureCount():
        raise RuntimeError("Im Rechengebiet wurden keine verwendbaren OSM-Parks gefunden.")

    def scenario(threshold, name):
        selected = run("extractbyexpression", INPUT=parks, EXPRESSION=f'"flaeche_m2" >= {threshold}')
        buffered = run("buffer", INPUT=selected, DISTANCE=300, SEGMENTS=20, DISSOLVE=False)
        joined = run("joinattributesbylocation", INPUT=points, JOIN=buffered, PREDICATE=[0],
                     JOIN_FIELDS=["flaeche_m2"], METHOD=1, DISCARD_NONMATCHING=False, PREFIX="park_")
        flags = field(joined, "versorgt", 1, 'if("park_flaeche_m2" IS NULL, 0, 1)')
        result = join_cells(cells, flags, ["versorgt"])
        return field(result, "ansatz", 2, repr(name)), selected.featureCount()

    ref, n_ref = scenario(10000, "REF")
    who, n_who = scenario(5000, "WHO05")
    compare = join_cells(ref, who, ["versorgt"], "who_")
    compare = field(compare, "beide", 1, '"versorgt" + "who_versorgt"')
    metric_cells = run("reprojectlayer", INPUT=compare, TARGET_CRS=metric)

    if compare.featureCount() != len(residents):
        raise RuntimeError("Der Variantenvergleich enthält nicht alle Zellen.")
    counts = [0, 0, 0]
    for f in compare.getFeatures():
        a, b = f["versorgt"], f["who_versorgt"]
        if a not in (0, 1) or b not in (0, 1) or a > b:
            raise RuntimeError(f"Ungültiger Variantenvergleich für Zelle {f['zelle_id']}.")
        counts[a + b] += f["ew"]
    total = sum(residents.values())
    if sum(counts) != total:
        raise RuntimeError("Die Einwohnerzahl des Vergleichs stimmt nicht mit dem Zensus-Import überein.")

    output_path = temp / "gruenzugang_marburg.gpkg"
    write_package(output_path, {
        "marburg": city, "rechengebiet": region, "parks": parks, "zensus_import": inside,
        "zensus_punkte": points,
        "zensus_zellen": cells, "REF": ref, "WHO05": who, "vergleich": metric_cells,
    }, project.transformContext())
    dataset = gdal.OpenEx(str(output_path), gdal.OF_VECTOR)
    if dataset.GetLayerByName("vergleich").GetFeatureCount() != len(residents):
        raise RuntimeError("Vollständigkeitsprüfung des gespeicherten GeoPackage fehlgeschlagen.")
    dataset = None
    output_path.replace(output / output_path.name)
    with (output / "quoten.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Variante", "Mindestfläche_m2", "Distanz_m", "Parks", "Einwohner_versorgt", "Einwohner_gesamt", "Quote_prozent"])
        for name, threshold, n, served in (
            ("REF", 10000, n_ref, counts[2]), ("WHO05", 5000, n_who, counts[1] + counts[2]),
        ):
            writer.writerow([name, threshold, 300, n, served, total, f"{100 * served / total:.4f}".replace(".", ",")])
    print(f"QGIS {Qgis.QGIS_VERSION}, Stadtmerkmale {city.featureCount()}, Zellen {len(residents)}, "
          f"Zellen ohne gültige Zahl {inside.featureCount() - len(residents)}, Parks {parks.featureCount()}")
    print(f"Einwohner unversorgt / nur WHO05 / in beiden: {counts}; Gesamt: {total}")
    print((output / "quoten.csv").read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bkg", required=True, help="BKG-Layer, z. B. 'daten.gpkg|layername=vg250_gem'")
    parser.add_argument("--zensus", required=True, type=Path, help="Destatis-ZIP oder CSV mit 100-m-Bevölkerungsraster")
    parser.add_argument("--osm", required=True, type=Path, help="OSM-XML mit vollständigen Parkobjekten")
    parser.add_argument("--output", required=True, type=Path, help="Neuer Ergebnisordner")
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"Der Ergebnisordner existiert bereits: {args.output}")
    QgsApplication.setPrefixPath("/usr", True)
    app = QgsApplication([], False)
    app.initQgis()
    Processing.initialize()
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        work = Path(temp)
        output = work / "ergebnis"
        output.mkdir()
        calculate(args, work, output)
        output.rename(args.output)


if __name__ == "__main__":
    main()
