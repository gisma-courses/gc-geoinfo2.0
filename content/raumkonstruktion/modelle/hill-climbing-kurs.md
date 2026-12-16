## IM KURS: LOKALE SUCHE UND VORGEGEBENE LANDSCHAFT

Dieses eingebettete Modell ist Uri Wilenskys **Hill Climbing Example**. Standard ist die ursprüngliche Suche in acht Nachbarn. Die Kursfassung ergänzt Messgrößen und macht die Vierernachbarschaft als Versuchsbedingung zugänglich.

**Regel:** Jede Person vergleicht den Farbwert ihrer aktuellen Zelle mit den acht benachbarten Zellen und geht mit `uphill pcolor` zu einem hoeheren Wert. Bei Gleichstand wird zufaellig gewaehlt. Es werden nur lokale Nachbarn betrachtet; niemand kennt das globale Maximum. Die Landschaft entsteht vor dem Lauf aus 100 zufaellig eingefaerbten Zellen und 20 Diffusionsschritten. 800 Agenten starten auf unterschiedlichen Zellen. Beim spaeteren Bewegen duerfen sich mehrere Agenten eine Zelle teilen. Eine Person wird als am Gipfel markiert, wenn sie sich nicht mehr bewegt; sobald alle markiert sind, endet der Lauf.

**Bedienung:** `setup`, dann `go` für den Lauf oder `go once` für einen Schritt. **Suchnachbarn** legt fest, ob `uphill` oder `uphill4` eingesetzt wird. Stellt die Wahl vor dem Lauf ein und beginnt den Vergleich jeweils mit einem neuen Setup.

**Was entsteht?** Ansammlungen und lokale Endpunkte ergeben sich aus lokalen Suchschritten und Ausgangslagen. Die Huegel selbst sind bereits vorgegeben und werden nicht durch Besuche veraendert. Fuer einen Instagram-Hotspot muesste die Attraktivitaet eines Orts durch Besuche, Empfehlungen oder Sichtbarkeit veraendert werden. Diesen Mechanismus untersucht anschliessend die Raumwelt.

**Quellen und Zuordnung:** Wilensky, U. (2007), Hill Climbing Example, stellt diesen Code und seine Nachbarschaftsregel bereit: https://ccl.northwestern.edu/netlogo/models/HillClimbingExample . Epstein, J. M., Agent-Based Computational Models and Generative Social Science, erlaeutert die Frage, welche Makromuster durch lokale Regeln erzeugt werden koennen: https://assets.press.princeton.edu/chapters/s8277.pdf . Das Beispiel ist gemeinfrei; die folgende englische Originalbeschreibung bleibt erhalten.

---

