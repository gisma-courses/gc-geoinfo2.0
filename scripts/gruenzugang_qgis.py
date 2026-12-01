"""Rückfallskript für den Python-Editor des geöffneten Marburger QGIS-Projekts."""

from pathlib import Path

import processing
from qgis.core import QgsProject, QgsVectorFileWriter, QgsVectorLayer

MINDESTFLAECHE_M2 = 10000
DISTANZ_M = 300
ANSATZ = "REF_TEST"


def main():
    project = QgsProject.instance()
    if not project.fileName():
        raise RuntimeError("Öffnet zuerst Gruenzugang_Marburg.qgz.")
    data = Path(project.fileName()).parent / "daten" / "gruenzugang.gpkg"
    if not data.is_file():
        raise RuntimeError(f"Die Arbeitsdaten fehlen: {data}")
    output = data.parent / f"{ANSATZ}.gpkg"
    if output.exists():
        raise RuntimeError(f"{output.name} existiert bereits. Wählt oben einen neuen ANSATZ für einen weiteren Lauf.")

    def load(name):
        layer = QgsVectorLayer(f"{data}|layername={name}", name, "ogr")
        if not layer.isValid():
            raise RuntimeError(f"Der Eingabelayer {name} ließ sich nicht öffnen.")
        return layer

    parks = load("parks")
    zensus_punkte = load("zensus_punkte")
    zensus_zellen = load("zensus_zellen")

    park_auswahl = processing.run("native:extractbyexpression", {
        "INPUT": parks, "EXPRESSION": f'"flaeche_m2" >= {MINDESTFLAECHE_M2}',
        "OUTPUT": "memory:",
    })["OUTPUT"]
    puffer = processing.run("native:buffer", {
        "INPUT": park_auswahl, "DISTANCE": DISTANZ_M, "SEGMENTS": 20,
        "DISSOLVE": False, "OUTPUT": "memory:",
    })["OUTPUT"]
    treffer = processing.run("native:joinattributesbylocation", {
        "INPUT": zensus_punkte, "JOIN": puffer, "PREDICATE": [0],
        "JOIN_FIELDS": ["flaeche_m2"], "METHOD": 1,
        "DISCARD_NONMATCHING": False, "PREFIX": "park_", "OUTPUT": "memory:",
    })["OUTPUT"]
    punkte = processing.run("native:fieldcalculator", {
        "INPUT": treffer, "FIELD_NAME": "versorgt", "FIELD_TYPE": 1,
        "FORMULA": 'if("park_flaeche_m2" IS NULL, 0, 1)', "OUTPUT": "memory:",
    })["OUTPUT"]
    zellen = processing.run("native:joinattributestable", {
        "INPUT": zensus_zellen, "INPUT_2": punkte,
        "FIELD": "zelle_id", "FIELD_2": "zelle_id", "FIELDS_TO_COPY": ["versorgt"],
        "METHOD": 1, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "memory:",
    })["OUTPUT"]
    ergebnis = processing.run("native:fieldcalculator", {
        "INPUT": zellen, "FIELD_NAME": "ansatz", "FIELD_TYPE": 2,
        "FORMULA": repr(ANSATZ), "OUTPUT": "memory:",
    })["OUTPUT"]

    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = ANSATZ
    status, message, *_ = QgsVectorFileWriter.writeAsVectorFormatV3(
        ergebnis, str(output), project.transformContext(), options
    )
    if status != QgsVectorFileWriter.NoError:
        raise RuntimeError(message)
    result = QgsVectorLayer(f"{output}|layername={ANSATZ}", ANSATZ, "ogr")
    if not result.isValid():
        raise RuntimeError(f"Die Ergebnisdatei ließ sich nicht öffnen: {output}")
    project.addMapLayer(result)
    print(f"{ANSATZ}: {park_auswahl.featureCount()} Parks, {result.featureCount()} Zellen, gespeichert in {output.name}.")


main()
