"""Installierbares QGIS-Processing-Werkzeug für die Grünzugangsrechnung."""

import processing
from qgis.core import (
    QgsExpression,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingMultiStepFeedback,
    QgsProcessingParameterDistance,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterNumber,
    QgsProcessingParameterString,
    QgsUnitTypes,
)


class GruenzugangBerechnen(QgsProcessingAlgorithm):
    """Die sechs Schritte aus dem Editor-Skript mit Eingaben aus einem Dialog."""

    def name(self):
        return "gruenzugang_berechnen"

    def displayName(self):
        return "Grünzugang berechnen"

    def group(self):
        return "Grünzugang"

    def groupId(self):
        return "gruenzugang"

    def createInstance(self):
        return GruenzugangBerechnen()

    def shortHelpString(self):
        return (
            "Wählt Parks nach der Mindestfläche aus und entscheidet je Zensus-Zellmittelpunkt, "
            "ob er einen Parkpuffer schneidet. Ein Treffer ergibt versorgt = 1. "
            "Die Ausgabe enthält die Zensusquadrate mit zelle_id, ew, versorgt und ansatz.\n\n"
            "Parkflächen benötigen flaeche_m2 in Quadratmetern und ein projiziertes KBS mit Meter-Einheiten. "
            "Zensuspunkte und -quadrate benötigen dieselben eindeutigen Zell-IDs im Feld zelle_id. "
            "Die Einwohnerzahl steht im Feld ew der Quadrate.\n\n"
            "Marburger Referenztest: 10.000 m², 300 m, REF_TEST. Für WHO05: 5.000 m², 300 m, WHO05."
        )

    def initAlgorithm(self, config=None):
        # Die Eingaben bekommen Namen, Typen und Standardwerte für den Werkzeugdialog.
        self.addParameter(QgsProcessingParameterFeatureSource(
            "PARKS", "Parkpolygone mit flaeche_m2", [QgsProcessing.TypeVectorPolygon]
        ))
        self.addParameter(QgsProcessingParameterFeatureSource(
            "PUNKTE", "Zensus-Zellmittelpunkte", [QgsProcessing.TypeVectorPoint]
        ))
        self.addParameter(QgsProcessingParameterFeatureSource(
            "ZELLEN", "Zensusquadrate mit Einwohnerzahl", [QgsProcessing.TypeVectorPolygon]
        ))
        self.addParameter(QgsProcessingParameterNumber(
            "MINDESTFLAECHE_M2", "Mindestfläche je Park (m²)",
            type=QgsProcessingParameterNumber.Double, defaultValue=10000, minValue=0,
        ))
        self.addParameter(QgsProcessingParameterDistance(
            "DISTANZ_M", "Abstand zum Park (m)", defaultValue=300, parentParameterName="PARKS", minValue=0,
        ))
        self.addParameter(QgsProcessingParameterString("ANSATZ", "Name des Ansatzes", defaultValue="REF_TEST"))
        self.addParameter(QgsProcessingParameterFeatureSink(
            "OUTPUT", "Zensusquadrate mit Versorgung", QgsProcessing.TypeVectorPolygon
        ))

    def processAlgorithm(self, parameters, context, feedback):
        # QGIS löst die Eingaben auf, bevor die Rechenkette startet.
        inputs = (
            ("PARKS", ("flaeche_m2",), ()),
            ("PUNKTE", ("zelle_id",), ("park_flaeche_m2", "versorgt")),
            ("ZELLEN", ("zelle_id", "ew"), ("versorgt", "ansatz")),
        )
        for key, required, computed in inputs:
            source = self.parameterAsSource(parameters, key, context)
            if source is None or not source.sourceCrs().isValid():
                raise QgsProcessingException(f"{key}: Wählt einen gültigen Layer mit Koordinatensystem.")
            if key == "PARKS":
                crs = source.sourceCrs()
                if crs.isGeographic() or crs.mapUnits() != QgsUnitTypes.DistanceMeters:
                    raise QgsProcessingException("PARKS benötigt ein projiziertes KBS mit Meter-Einheiten.")
            fields = set(source.fields().names())
            missing = set(required) - fields
            if missing:
                raise QgsProcessingException(f"{key}: Fehlende Felder: {', '.join(sorted(missing))}.")
            collisions = set(computed) & fields
            if collisions:
                raise QgsProcessingException(
                    f"{key}: Wählt den ursprünglichen Eingabelayer. Ergebnisfelder vorhanden: "
                    f"{', '.join(sorted(collisions))}."
                )

        minimum = self.parameterAsDouble(parameters, "MINDESTFLAECHE_M2", context)
        distance = self.parameterAsDouble(parameters, "DISTANZ_M", context)
        ansatz = self.parameterAsString(parameters, "ANSATZ", context).strip()
        if not ansatz:
            raise QgsProcessingException("Gebt dem Ansatz einen Namen, etwa REF_TEST.")
        progress = QgsProcessingMultiStepFeedback(6, feedback)

        # Die Teilschritte erhalten denselben Kontext. QGIS verwaltet darin die
        # temporären Zwischenlayer, während der letzte Schritt die Ausgabe schreibt.
        def run(step, algorithm, **arguments):
            progress.setCurrentStep(step)
            arguments.setdefault("OUTPUT", "memory:")
            return processing.run(
                algorithm, arguments, context=context, feedback=progress, is_child_algorithm=True,
            )["OUTPUT"]

        # 1. Nur Parkobjekte mit mindestens der gewählten Fläche weitergeben.
        park_auswahl = run(0, "native:extractbyexpression",
                           INPUT=parameters["PARKS"], EXPRESSION=f'"flaeche_m2" >= {minimum}')
        if progress.isCanceled():
            return {}

        # 2. Die Distanzfläche erzeugen. Das Flächenfeld bleibt am Puffer erhalten.
        puffer = run(1, "native:buffer", INPUT=park_auswahl, DISTANCE=distance, SEGMENTS=20, DISSOLVE=False)
        if progress.isCanceled():
            return {}

        # 3. Pro Zellmittelpunkt höchstens einen Puffer übernehmen. Alle Punkte bleiben erhalten.
        treffer = run(2, "native:joinattributesbylocation",
                      INPUT=parameters["PUNKTE"], JOIN=puffer, PREDICATE=[0],
                      JOIN_FIELDS=["flaeche_m2"], METHOD=1, DISCARD_NONMATCHING=False, PREFIX="park_")
        if progress.isCanceled():
            return {}

        # 4. Ein vorhandener Puffer-Treffer wird als 1, ein fehlender als 0 gespeichert.
        punkte = run(3, "native:fieldcalculator", INPUT=treffer, FIELD_NAME="versorgt", FIELD_TYPE=1,
                     FORMULA='if("park_flaeche_m2" IS NULL, 0, 1)')
        if progress.isCanceled():
            return {}

        # 5. Die Entscheidung per zelle_id von den Punkten auf die Kartenquadrate übertragen.
        zellen = run(4, "native:joinattributestable", INPUT=parameters["ZELLEN"], INPUT_2=punkte,
                     FIELD="zelle_id", FIELD_2="zelle_id", FIELDS_TO_COPY=["versorgt"],
                     METHOD=1, DISCARD_NONMATCHING=False, PREFIX="")
        if progress.isCanceled():
            return {}

        # 6. Den Ansatz als Text speichern. QGIS bestimmt den Ausgabepfad aus dem Dialog.
        ergebnis = run(5, "native:fieldcalculator", INPUT=zellen, FIELD_NAME="ansatz", FIELD_TYPE=2,
                       FORMULA=QgsExpression.quotedString(ansatz),
                       OUTPUT=parameters.get("OUTPUT", QgsProcessing.TEMPORARY_OUTPUT))
        return {"OUTPUT": ergebnis}
