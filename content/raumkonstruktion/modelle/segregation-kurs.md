## IM KURS: NACHBARSCHAFT UND UNBEABSICHTIGTE ORDNUNG

Dieses eingebettete Modell ist Uri Wilenskys **Segregation**. Die Umzugsregel ist unveraendert. Die Kursfassung ergänzt eine Zufallsreferenz. Diese deutsche Lesehilfe ergaenzt die originale Modellbeschreibung weiter unten. Die ergaenzte Fassung behaelt die Lizenz CC BY-NC-SA 3.0 des Modells.

**Regel:** Zwei zufaellig zugewiesene Agententypen bewerten den Anteil gleicher Typen in den acht Nachbarzellen. Der Regler `%-similar-wanted` gibt den Mindestanteil an. Leere Nachbarzellen zaehlen nicht zum Nenner; ohne Nachbarn gilt die Person als zufrieden. Unzufriedene Agenten bewegen sich in zufaelliger Richtung und Entfernung bis zu einem freien Platz. Erst nach den Umzuegen werden Zufriedenheit und Kennzahlen neu bestimmt. Ein Umzug garantiert deshalb keinen zufriedenstellenden Zielort. Die Welt besitzt umlaufende Raender. Der Lauf stoppt, sobald alle zufrieden sind.

**Bedienung:** `density` bestimmt die anfangs besetzten Plaetze und wird erst mit `setup` wirksam. Waehlt beispielsweise `%-similar-wanted = 30`, dann `setup` und `go`. Der Typ wird nicht gelernt und wechselt nicht. Die Schwelle ist fuer alle gleich. Die Umsetzung enthaelt weder Einkommen noch Wohnpreise, institutionelle Diskriminierung oder eine soziale Lernregel.

**Kennzahl:** `% similar` ist der Anteil gleichartiger Nachbarschaftsbeziehungen an allen gezaehlten Nachbarschaftsbeziehungen. Er ist in dieser konkreten Implementierung nach Nachbarschaftsgroesse gewichtet; er ist kein ungewichteter Mittelwert der Prozentwerte aller Personen. `% unhappy` ist der Anteil unzufriedener Agenten. Im Beispiel wird etwa 30 Prozent gewuenschte Aehnlichkeit mit der resultierenden Aehnlichkeit verglichen; eine bestimmte Endzahl wird nicht garantiert.

**Was entsteht?** Die staerkere raeumliche Trennung kann aus vielen lokalen Entscheidungen entstehen, ohne einen zentralen Trennungsplan. Ein aehnliches Kartenbild in einer wirklichen Stadt belegt diesen Mechanismus nicht. Die Raumwelt fuehrt spaeter veraenderliche Ortsbewertungen und soziale Weitergabe hinzu; beides ist hier noch nicht implementiert.

**Quellen und Zuordnung:** Schelling, T. C. (1971), Dynamic Models of Segregation, Journal of Mathematical Sociology 1(2), 143-186: https://doi.org/10.1080/0022250X.1971.9989794 . Schelling, T. C. (1978), Micromotives and Macrobehavior, liefert den Zusammenhang zwischen individuellen Motiven und kollektivem Ergebnis. Wilensky, U. (1997), NetLogo Segregation model, dokumentiert die konkrete Umsetzung: https://ccl.northwestern.edu/netlogo/models/Segregation . Originalautor, Beschreibung und Lizenz folgen unten.

---

