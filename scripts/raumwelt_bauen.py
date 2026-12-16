#!/usr/bin/env python3
"""Erzeugt das NetLogo-7-Modell aus Code und derselben ODD-Datei wie die Kursseite."""
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "content/raumkonstruktion/modelle"


def build():
    model = ET.Element("model", {"version": "NetLogo 7.0.0", "snapToGrid": "true"})
    ET.SubElement(model, "code").text = (MODELS / "raumwelt.nls").read_text()
    widgets = ET.SubElement(model, "widgets")

    def widget(tag, x, y, width, height, text=None, **attrs):
        if y >= 105:
            y += 48
        if "variable" in attrs:
            # NetLogo Desktop uses the display name for interface globals.
            attrs["display"] = attrs["variable"]
        node = ET.SubElement(widgets, tag, {k: str(v) for k, v in dict(x=x, y=y, width=width, height=height, **attrs).items()})
        node.text = text
        return node

    def button(x, y, width, label, command, forever=False):
        widget("button", x, y, width, 36, command, display=label, kind="Observer", forever=str(forever).lower(), disableUntilTicks="false")

    def slider(x, y, variable, lo, hi, default, step=1):
        widget("slider", x, y, 225, 48, variable=variable, min=lo, max=hi, default=default, step=step, direction="Horizontal")

    def monitor(x, y, width, label, expression, precision=2):
        widget("monitor", x, y, width, 56, expression, display=label, fontSize=12, precision=precision)

    widget("view", 250, 105, 527, 527, patchSize=17, minPxcor=-15, maxPxcor=15, minPycor=-15, maxPycor=15,
           wrappingAllowedX="false", wrappingAllowedY="false", frameRate=12, fontSize=12,
           showTickCounter="true", tickCounterLabel="Schritte", updateMode=1)
    for x, label, command, forever, width in [
        (10, "Neu starten", "setup", False, 120), (140, "Start / Stopp", "go", True, 145),
        (295, "Ein Schritt", "go", False, 115), (420, "40 Schritte", "repeat 40 [go]", False, 130),
        (560, "Erlebnis setzen", "erlebnis", False, 150), (720, "Andere Person", "andere-person", False, 160),
    ]:
        button(x, 10, width, label, command, forever)
    stages = ["Suche", "Ressourcen", "Erfahrung", "Weitergabe", "Gemeinsame Spuren", "Nutzungsfeedback"]
    for i, label in enumerate(stages):
        button(10 + i * 147, 57, 141, label, f"stufe {i + 1}")
    button(10, 102, 290, "Vergleich A: nur eigene Warnung", "demo -1 false")
    button(310, 102, 340, "Vergleich B: Warnung weitergeben", "demo -1 true")
    button(660, 102, 355, "Vergleich C: Empfehlung weitergeben", "demo 1 true")
    for i, variable in enumerate([
        "knappheit?", "eigene-erfahrung?", "lernen-von-anderen?", "gemeinsame-spuren?", "nutzungsfeedback?",
    ]):
        widget("switch", 10, 112 + i * 45, 225, 37, variable=variable, on="false")
    for y, var, lo, hi, default, step in [
        (345, "personen", 20, 200, 100, 10),
        (401, "maximale-sicht", 1, 6, 4, 1),
        (457, "startwert", 1, 999, 42, 1),
        (513, "erkundung", 0, 30, 5, 1),
        (569, "nachwuchs", 0, 0.6, 0.12, 0.02),
        (655, "impuls", -1, 1, -1, 0.1),
        (711, "bewertungsgewicht", 0, 4, 2, 0.1),
        (767, "lernrate", 0, 1, 0.35, 0.05),
        (823, "vergessen", 0, 0.05, 0.003, 0.001),
        (879, "praesenz", -0.5, 0.5, 0.15, 0.05),
        (935, "bewertungsradius", 0, 4, 2, 1),
    ]:
        slider(10, y, var, lo, hi, default, step)
    button(10, 626, 108, "Warnung", "warnung")
    button(126, 626, 109, "Empfehlung", "empfehlung")
    choice = widget("chooser", 790, 110, 225, 50, variable="ansicht", current=0)
    for value in ["Ressourcen", "Nutzung", "Persoenliche Bewertung", "Geteilte Bewertung", "Kontaktgruppen"]:
        ET.SubElement(choice, "choice", {"type": "string", "value": value})
    button(790, 170, 225, "Ansicht anwenden", "zeichnen")
    land = widget("chooser", 790, 215, 225, 50, variable="landschaft", current=0)
    for value in ["Zwei Zentren", "Gleich verteilt"]:
        ET.SubElement(land, "choice", {"type": "string", "value": value})
    for i, (label, expr, prec) in enumerate([
        ("Ausgewaehlte Person", "fokus", 0), ("Informierte am Erlebnisort", "informierte", 0),
        ("Gesetzte Erlebnisse", "impulse", 0), ("Nachrichten uebernommen", "kontakte", 0),
        ("Mittlerer Vorrat", "mean [vorrat] of turtles", 2),
    ]):
        monitor(790, 279 + i * 64, 225, label, expr, prec)
    monitor(250, 650, 168, "Urteil der gelben Person", "urteil-fokus")
    monitor(430, 650, 168, "Geteilt am Erlebnisort", "geteilter-ruf")
    monitor(610, 650, 168, "Nutzung am Erlebnisort", "aktuelle-nutzung")
    monitor(790, 650, 225, "Bilanz / Grenzen stimmen?", "bilanz-ok?", 0)
    monitor(790, 600, 225, "Erlebnis-Status", 'ifelse-value (ereignis-ort < 0) ["Noch kein Erlebnis"] [(word "Ort " ereignis-ort " / Schritt " ereignis-tick)]', 0)

    def plot(x, y, width, title, ymin, ymax, pens):
        p = widget("plot", x, y, width, 210, display=title, xAxis="Schritte", yAxis="Wert", xMin=0, xMax=100,
                   yMin=ymin, yMax=ymax, autoPlotX="true", autoPlotY="true", legend="true")
        ET.SubElement(p, "setup")
        ET.SubElement(p, "update")
        for label, color, command in pens:
            pen = ET.SubElement(p, "pen", display=label, interval="1.0", mode="0", color=str(color), legend="true")
            ET.SubElement(pen, "setup")
            ET.SubElement(pen, "update").text = command.replace("plot ", "plotxy ticks ", 1)

    plot(640, 720, 375, "Bewertung des letzten Erlebnisorts", -1, 1,
         [("gelbe Person", -1184463, "plot urteil-fokus"), ("privates Mittel", -13345367, "plot private-bewertung"), ("geteilt", -2674135, "plot geteilter-ruf")])
    plot(640, 945, 375, "Verbreitung und Nutzung", 0, 100,
         [("Informierte", -10899396, "plot informierte"), ("Nutzung", -8630108, "plot aktuelle-nutzung")])
    plot(250, 720, 375, "Ressourcen und Versorgung", 0, 20,
         [("Ressource / Person", -10899396, "plot sum [ressourcen] of patches / count turtles"),
          ("Vorrat / Person", -8630108, "plot mean [vorrat] of turtles")])
    plot(250, 945, 375, "Urteile aller Personen zum Erlebnisort", 0, 100,
         [("negativ", -2674135, "plot ifelse-value (ereignis-ort < 0) [0] [count turtles with [item ereignis-ort wissen <= -0.1]]"),
          ("nahe null", -7500403, "plot ifelse-value (ereignis-ort < 0) [count turtles] [count turtles with [abs (item ereignis-ort wissen) < 0.1]]"),
          ("positiv", -13345367, "plot ifelse-value (ereignis-ort < 0) [0] [count turtles with [item ereignis-ort wissen >= 0.1]]")])
    kontakte = widget("chooser", 10, 991, 225, 50, variable="kontaktquelle", current=0)
    for value in ["Nahraum", "Beziehungsnetz"]:
        ET.SubElement(kontakte, "choice", {"type": "string", "value": value})
    slider(10, 1047, "binnenkontakte", 0, 100, 75, 5)
    monitor(10, 1103, 225, "Binnenbindungen im Netz (%)", "binnenanteil-netz", 1)
    button(10, 1170, 225, "Messwerte in Commander", "messwerte")
    button(10, 1210, 225, "Gegenerzählung zum selben Ort", "gegenerzaehlung")
    monitor(250, 1170, 179, "Vorrats-Gini", "vorrat-gini", 3)
    monitor(441, 1170, 179, "Unterdeckung (%)", "anteil-unterdeckt", 1)
    monitor(640, 1170, 179, "Fernkontakte (> 3 Zellen)", "fernkontakte", 0)
    monitor(836, 1170, 179, "Kontakte A ↔ B", "gruppenwechsel", 0)
    monitor(250, 1236, 179, "Top 10 Nutzung (%)", "top-zehn-nutzung", 1)
    monitor(441, 1236, 179, "Urteil A / B", "(list (precision (gruppenurteil 0) 2) (precision (gruppenurteil 1) 2))")
    plot(640, 1236, 375, "Informierte nach Kontaktgruppe (%)", 0, 100,
         [("A", -11221820, "plot informiert-in-gruppe 0"), ("B", -955883, "plot informiert-in-gruppe 1")])
    ET.SubElement(model, "info").text = (MODELS / "raumwelt-info.md").read_text()
    shapes = ET.SubElement(model, "turtleShapes")
    for name in ["default", "person"]:
        s = ET.SubElement(shapes, "shape", name=name, rotatable="false", editableColorIndex="0")
        ET.SubElement(s, "circle", x="30", y="30", diameter="240", color="-7500403", filled="true", marked="true")
        ET.SubElement(s, "circle", x="30", y="30", diameter="240", color="-16777216", filled="false", marked="false")
    links = ET.SubElement(model, "linkShapes")
    link = ET.SubElement(links, "shape", name="default", curviness="0.0")
    lines = ET.SubElement(link, "lines")
    for offset, visible in [(-0.2, False), (0, True), (0.2, False)]:
        line = ET.SubElement(lines, "line", x=str(offset), visible=str(visible).lower())
        for value in ([1.0, 0.0] if visible else [0.0, 1.0]):
            ET.SubElement(line, "dash", value=str(value))
    indicator = ET.SubElement(link, "indicator")
    arrow = ET.SubElement(indicator, "shape", name="link direction", rotatable="true", editableColorIndex="0")
    for endx in [90, 210]:
        ET.SubElement(arrow, "line", startX="150", startY="150", endX=str(endx), endY="180", marked="true", color="-7500403")
    ET.SubElement(model, "previewCommands").text = "setup repeat 40 [go]"
    ET.indent(model)
    xml = ET.tostring(model, encoding="unicode")
    # NetLogo Web reads code-bearing fields as CDATA; XML-escaped operators
    # otherwise arrive at its compiler as literal entities.
    for node in model.iter():
        if node.text and node.text.strip() and node.tag in {"code", "info", "button", "monitor", "update", "previewCommands"}:
            old = ET.tostring(node, encoding="unicode")
            new = old.replace(escape(node.text), '<![CDATA[' + node.text + ']]>', 1)
            xml = xml.replace(old, new, 1)
    (MODELS / "raumwelt.nlogox").write_text('<?xml version="1.0" encoding="utf-8"?>\n' + xml)
    print("Erzeugt:", MODELS / "raumwelt.nlogox")


if __name__ == "__main__":
    build()
