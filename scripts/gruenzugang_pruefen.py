"""Prüft im QGIS-Python-Editor die Ergebnisdatei gegen den bereitgestellten REF-Layer."""

from pathlib import Path

from qgis.core import (
    QgsCategorizedSymbolRenderer,
    QgsFeature,
    QgsField,
    QgsFillSymbol,
    QgsProject,
    QgsRendererCategory,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import QVariant

ANSATZ = "REF_TEST"
ERGEBNISORDNER = "daten"  # Für die Werkzeugkiste: "daten/toolbox"


def zellwerte(layer):
    fields = ("zelle_id", "ew", "versorgt")
    if not set(fields).issubset(layer.fields().names()):
        raise ValueError(f"{layer.name()} benötigt die Felder zelle_id, ew und versorgt.")
    values = {}
    for feature in layer.getFeatures():
        key, weight, served = (feature[field] for field in fields)
        if not isinstance(key, str) or not key or key in values:
            raise ValueError(f"{layer.name()}: leere oder doppelte Zell-ID {key}.")
        if not isinstance(weight, int) or weight < 0 or served not in (0, 1):
            raise ValueError(f"{layer.name()}: ungültiger Wert für Zelle {key}.")
        values[key] = (weight, served)
    return values


def main():
    if ANSATZ not in ("REF_TEST", "WHO05"):
        raise ValueError("Setzt ANSATZ auf REF_TEST oder WHO05.")
    project = QgsProject.instance()
    if not project.fileName():
        raise RuntimeError("Öffnet zuerst Gruenzugang_Marburg.qgz.")
    project_folder = Path(project.fileName()).parent
    data = project_folder / "daten"
    output = project_folder / ERGEBNISORDNER / f"{ANSATZ}.gpkg"
    ref = QgsVectorLayer(f"{data / 'gruenzugang.gpkg'}|layername=REF", "REF", "ogr")
    result = QgsVectorLayer(str(output), ANSATZ, "ogr")
    if not ref.isValid() or not result.isValid():
        raise RuntimeError(f"Erwartet werden REF in gruenzugang.gpkg und {output} mit einem Ergebnislayer.")

    baseline = zellwerte(ref)
    current = zellwerte(result)
    missing = baseline.keys() - current.keys()
    extra = current.keys() - baseline.keys()
    common = baseline.keys() & current.keys()
    weights = sum(baseline[key][0] != current[key][0] for key in common)
    if ANSATZ == "REF_TEST":
        differences = sum(baseline[key][1] != current[key][1] for key in common)
    else:
        differences = sum(baseline[key][1] > current[key][1] for key in common)
    print(f"{ANSATZ}: {len(common)} verglichene IDs, {len(missing)} fehlend, {len(extra)} zusätzlich, "
          f"{weights} veränderte Einwohnerzahlen, {differences} unzulässige Versorgungswechsel.")
    if missing or extra or weights or differences or not common:
        raise ValueError("Die Prüfung ist fehlgeschlagen. Kontrolliert die Eingabelayer, Parameter und Joins.")
    print("Zellprüfung bestanden.")
    if ANSATZ == "REF_TEST":
        return

    toolbox = output.parent.resolve() != data.resolve()
    if toolbox:
        editor = QgsVectorLayer(str(data / "WHO05.gpkg"), "WHO05 aus dem Editor", "ogr")
        if not editor.isValid():
            raise RuntimeError("Für den Werkzeugtest braucht ihr zuerst daten/WHO05.gpkg aus dem Editor-Lauf.")
        editor_values = zellwerte(editor)
        differences = sum(editor_values.get(key) != current.get(key) for key in editor_values.keys() | current.keys())
        print(f"Toolbox und Editor: {differences} abweichende Zellen bei WHO05.")
        if differences:
            raise ValueError("WHO05 aus der Werkzeugkiste weicht vom bestätigten Editor-Lauf ab.")

    total = sum(weight for weight, served in baseline.values())
    if total <= 0:
        raise ValueError("Der REF-Layer benötigt eine positive Gesamteinwohnerzahl.")
    n_ref = sum(weight for weight, served in baseline.values() if served)
    n_who = sum(weight for weight, served in current.values() if served)
    print(f"Einwohner gesamt: {total}. REF: {n_ref} ({100 * n_ref / total:.4f} %), "
          f"WHO05: {n_who} ({100 * n_who / total:.4f} %).")
    print(f"Zuwachs: {n_who - n_ref} Einwohner, {100 * (n_who - n_ref) / total:.4f} Prozentpunkte.")
    if toolbox:
        return

    compare = QgsVectorLayer("Polygon", "Vergleich REF und WHO05", "memory")
    compare.setCrs(ref.crs())
    provider = compare.dataProvider()
    provider.addAttributes([
        QgsField("zelle_id", QVariant.String), QgsField("ew", QVariant.Int),
        QgsField("ref", QVariant.Int), QgsField("who05", QVariant.Int),
        QgsField("beide", QVariant.Int),
    ])
    compare.updateFields()
    features = []
    for original in ref.getFeatures():
        key = original["zelle_id"]
        weight, a = baseline[key]
        _, b = current[key]
        feature = QgsFeature(compare.fields())
        feature.setGeometry(original.geometry())
        feature.setAttributes([key, weight, a, b, a + b])
        features.append(feature)
    if not provider.addFeatures(features)[0]:
        raise RuntimeError("Die Vergleichskarte konnte nicht erstellt werden.")
    categories = []
    for value, color, label in (
        (0, "#dddddd", "In beiden unversorgt"),
        (1, "#e07a31", "Nur WHO05"),
        (2, "#37836f", "In beiden versorgt"),
    ):
        symbol = QgsFillSymbol.createSimple({"color": color, "outline_style": "no"})
        categories.append(QgsRendererCategory(value, symbol, label))
    compare.setRenderer(QgsCategorizedSymbolRenderer("beide", categories))
    compare.updateExtents()
    project.addMapLayer(compare)

    print("Zum Sichern der Vergleichskarte den Layer als GeoPackage exportieren.")


main()
