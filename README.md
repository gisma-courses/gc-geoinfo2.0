# Geoinformatik-Basiskurs

![Titelbild des Geoinformatik-Basiskurses](assets/images/splash-geoinformatik.jpg "Foto: C. Reudenbach")

Wie lässt sich eine geographische Frage so formulieren, dass sie mit Geodaten beantwortet werden kann? In diesem Seminar entwickelt ihr räumliche Modelle und setzt sie in QGIS um. An Karten und Kennzahlen untersucht ihr, wie die Wahl der Daten, der räumlichen Einheiten und der Rechenregeln das Ergebnis beeinflusst. Am Ende könnt ihr begründen, welche Aussage eure Analyse trägt und wo ihre Geltung endet.

## Lernziele

- **Begriffe messbar machen.** Ihr übersetzt Begriffe wie „eigenständiger Gipfel“ und „Grünzugang“ in prüfbare Kriterien. Dabei haltet ihr fest, welche Regeln aus einer Quelle stammen und welche Annahmen ihr für eure Untersuchung ergänzt.
- **Geodaten für eine Frage beurteilen.** Ihr prüft Datenherkunft, Auflösung, Koordinatenbezug und räumliche Abdeckung. Ihr erklärt zum Beispiel, warum die Nachbarschaft von Rasterzellen für eine Scharte wichtig ist oder warum Parks jenseits der Stadtgrenze in eine Versorgungsanalyse eingehen können.
- **Modellvarianten kontrolliert vergleichen.** Ihr verändert eine Annahme gezielt, haltet die übrigen Bedingungen fest und formuliert vor der Rechnung eine Erwartung. An Karten und Kennzahlen erklärt ihr, wo sich das Ergebnis ändert und worauf die Unterschiede zurückgehen.
- **Analysen wiederholen und prüfen.** Ihr dokumentiert Eingabedaten, Parameter und Verarbeitungsschritte. Ihr prüft Ergebnisse an konkreten räumlichen Einheiten und begründet, welche Schlüsse daraus für die ursprüngliche Frage folgen.

## Wie die Fallbeispiele aufeinander aufbauen

Im Fallbeispiel **„Der perfekte Gipfel“** leitet ihr aus einem digitalen Geländemodell Kennwerte wie Dominanz und Prominenz ab. Ihr vergleicht die veröffentlichte Bewertungsregel mit ihrer Umsetzung im Code und untersucht, was am Rand eines Geländeausschnitts noch bestimmt werden kann. [Résumé zum perfekten Gipfel](content/perfekter-gipfel/resume.qmd)

Bei **„Grünzugang“** übertragt ihr diese Modellkritik auf eine stadtgeographische Frage. Für Marburg untersucht ihr, wie sich eine niedrigere Mindestfläche für Parks auf den Anteil der Bevölkerung innerhalb von 300 Metern Luftlinie zum nächsten berücksichtigten Park auswirkt. Ihr verbindet die Entscheidung für jede Zensuszelle mit einer bevölkerungsgewichteten Quote und besprecht, welche Daten nötig wären, um Fußwege, Parkeingänge und Barrieren in das Modell einzubeziehen. [Résumé zum Grünzugang](content/gruenzugang/resume.qmd)

Der Block [**„Raumkonstruktion“**](content/raumkonstruktion/index.qmd) untersucht, wie aus lokalen Regeln und sozialem Lernen räumliche Ordnung entsteht. Hill Climbing, Schellings Segregationsmodell und eine eigene, von Sugarscape inspirierte Raumwelt laufen als eingebettete NetLogo-Modelle im Browser. In der Raumwelt lassen sich Ressourcenverbrauch, eigene Erfahrung, soziale Weitergabe, geteilte Ortsbewertungen und Nutzungsfeedback einzeln zuschalten. Die Modellbeschreibungen im Info-Tab dokumentieren Regeln, Grenzen und Literatur.

## Vom QGIS-Projekt zur nachvollziehbaren Analyse

Ihr erarbeitet den Lösungsweg zunächst interaktiv. Beim Grünzugang verwendet ihr die dokumentierten QGIS-Befehle, um den Ablauf als Skript und anschließend als parametrisierbares Werkzeug für die Processing-Werkzeugkiste umzusetzen. KI kann euch beim Entwurf unterstützen. Ihr gleicht den ersten Skriptlauf mit einer geprüften Referenz ab und kontrolliert danach, ob Skript und Werkzeug für jede Zensuszelle zur gleichen Entscheidung kommen. Die Arbeitsprodukte verbinden Karte, dokumentierte Modellentscheidungen, Variantenvergleich und eine kurze Einordnung der Aussagegrenzen.

## Kurswebsite und Quellen

Die veröffentlichten Materialien findet ihr auf der [Kurswebsite](https://gisma-courses.github.io/gc-geoinfo2.0/). Die Quarto-Quellen liegen unter `content/`. Mit `quarto render` erzeugt ihr die Website in `docs/`. Frühere Materialien liegen unter `archive/`.

Der Kurs gehört zur GISMA-Materialsammlung am Fachbereich Geographie der Philipps-Universität Marburg. Die Lehrenden verantworten die Inhalte und Einordnungen der Kursmaterialien. [GISMA-Materialsammlung](https://gisma-courses.github.io/gc/) · [Fachbereich Geographie](https://www.uni-marburg.de/fb19)

Die Kursmaterialien stehen unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
