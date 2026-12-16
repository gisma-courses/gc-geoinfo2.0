## WAS UNTERSUCHEN WIR?

Wie entstehen aus lokaler Suche, begrenztem Wissen, sozialem Lernen und gemeinsam hinterlassenen Bewertungen raeumliche Muster? Die Raumwelt ist ein eigenes, von Sugarscape inspiriertes Lehrmodell. Sie wird direkt in NetLogo Web ausgefuehrt. Alle Orte beginnen mit neutralen Bewertungen. Ein positives oder negatives Erlebnis betrifft zuerst genau eine Person an deren aktuellem Ort. Eine uebergeordnete Instanz legt weder einen Hotspot noch einen Angstraum fest.

Ressourcenlandschaft, Entscheidungsregel und Kontaktmoeglichkeiten sind vom Modell gesetzte Bedingungen. Die resultierende Verteilung von Personen, Wissen und Nutzung ist das zu untersuchende Ergebnis. Ein gemiedener Ort allein ist kein Nachweis fuer Angst.

## BEDIENUNG UND LERNWEG

1. Waehlt **Suche**, dann **Neu starten** und **Start / Stopp**. Betrachtet das Muster ohne Bewertungen.
2. Schaltet **Ressourcen** hinzu. Ressourcen werden bei Nutzung verbraucht und wachsen begrenzt nach.
3. Waehlt **Erfahrung**, pausiert und drueckt **Erlebnis setzen**. Das Vorzeichen bestimmt der Regler **impuls**. **Warnung** und **Empfehlung** setzen sofort ein negatives bzw. positives Erlebnis fuer die ausgewaehlte gelbe Person. Fuer andere Staerken dient der Regler zusammen mit Erlebnis setzen.
4. Mit **Weitergabe** lernen Personen voneinander. **kontaktquelle** wechselt zwischen Nahraum und dem beim Neustart gezogenen Beziehungsnetz.
5. **Gemeinsame Spuren** aktiviert oeffentliche Ortsbewertungen. Besuchende hinterlassen ihre Bewertung. Spaetere Besuchende nehmen sie wahr.
6. **Nutzungsfeedback** nimmt bisherige Nutzung in die Ortswahl auf. Positive **praesenz** zieht weitere Besuche an, negative beguenstigt Ausweichen.

Die drei Vergleichstasten starten jeweils einen vollstaendigen, reproduzierbaren Versuch neu: 100 Personen, gleiche Ressourcen auf allen Zellen, Startwert 42, maximale Sicht 4, Erkundung 8 Prozent, Bewertungsgewicht 3, Bewertungsradius 3, Nachwuchs 0,12, Lernrate 0,35, Vergessen 0,003, Praesenzwirkung 0,15. Nach 40 Schritten erhaelt die Person am naechsten zur Weltmitte ein Erlebnis; danach folgen 80 weitere Schritte. A verwendet nur eigene Erfahrung (Stufe 3), B fuegt allein Weitergabe hinzu (Stufe 4). C unterscheidet sich von B allein durch das positive Vorzeichen. Alle drei zeigen abschliessend die private Perspektive dieser Person.

Die sechs Schaltflaechen waehlen aufeinander aufbauende Regeln; alle fuenf Schalter sind auch einzeln bedienbar. Eine Stufenwahl setzt die laufende Welt und Erinnerungen **nicht** zurueck. **Neu starten** erzeugt mit dem gewaehlten Startwert dieselbe Ausgangswelt und loescht Erinnerungen, Erlebnisse, Kurven und Nutzung. Fuer einen kontrollierten Vergleich setzt ihr vor jedem Lauf die gewuenschten Regeln und startet neu. Beendet den vorherigen Lauf mit Start / Stopp.

Bei einer Stufenwahl wird auch eine passende Ansicht eingestellt. Ein gesetztes Erlebnis schaltet auf die persoenliche Perspektive. Die Ansicht kann danach frei gewechselt werden.

Die Anfangsparameter **personen**, **maximale-sicht**, **landschaft** und **startwert** werden mit Neu starten wirksam. Die uebrigen Parameter und Schalter koennen waehrend eines Laufs geaendert werden. Ueber **Ansicht anwenden** aktualisiert ihr die Kartendarstellung auch bei pausiertem Modell. **Andere Person** waehlt zufaellig eine andere Beobachtungsperspektive; das veraendert keine Erinnerung und keine Ortsbewertung.

## MODELLBESCHREIBUNG NACH ODD

### 1. Zweck und Muster

Zweck ist der Vergleich generativer Mechanismen. Beobachtet werden Nutzungskonzentrationen, Verbreitung einer Ortsbewertung, Unterschiede zwischen privater und geteilter Bewertung sowie deren zeitlicher Wandel. Die Anwendung als Angstraum oder positiver Hotspot entsteht durch die Interpretation des Vorzeichens. Es gibt keine kalibrierte Messung von Sicherheit, Attraktivitaet oder Angst. Ein Tick hat keine vorgegebene Entsprechung in Minuten.

### 2. Entitaeten, Zustaende und Skalen

Die Welt besteht aus 31 x 31 Zellen mit offenen Raendern. Eine Zelle kann hoechstens eine Person enthalten. Jede Zelle besitzt eine Kapazitaet, einen aktuellen Ressourcenvorrat, eine geteilte Bewertung zwischen -1 und +1, eine abklingende Nutzungsintensitaet und eine kumulierte Besuchsanzahl.

Personen besitzen fuer jede Zelle eine private Bewertung zwischen -1 und +1, eine individuelle Sichtweite, einen Bedarf, einen Ressourcenvorrat und eine zuletzt erhaltene bzw. selbst erzeugte Nachricht ueber einen Ort. Die Sichtweite wird gleichverteilt zwischen 1 und dem eingestellten Maximum gezogen; der Bedarf gleichverteilt zwischen 0,15 und 0,30. Der Anfangsvorrat liegt gleichverteilt zwischen 5 und 10. Das Personenmaximum bleibt weit unter der Zahl verfuegbarer Zellen.

Die Ansicht **Persoenliche Bewertung** zeigt das Wissen der gelb markierten Person. Personen sind rot, wenn sie den letzten Erlebnisort negativ (<= -0,10) bewerten, und blau bei positiver Bewertung (>= +0,10). Unterhalb dieser Schwellen bleiben sie weiss; Gelb markiert unabhaengig vom Urteil die ausgewaehlte Person. Diese Personenfarben beziehen sich immer auf den letzten Erlebnisort, auch wenn der Kartenhintergrund andere Variablen zeigt. Gerichtete rote oder blaue Linien verbinden bei einer tatsaechlichen Weitergabe die sendende mit der empfangenden Person; sie bleiben fuer einen Tick sichtbar. Die Grafik **Urteile aller Personen** zeigt die Anzahlen negativer, nahezu neutraler und positiver Bewertungen dieses Orts. Die Kurve **gelbe Person** zeigt deren einzelnes Urteil, **privates Mittel** den Mittelwert aller Personen. **Geteilte Bewertung** zeigt die oeffentliche Spur. Rot bedeutet negative, Blau positive und Grau nahezu neutrale Bewertung. **Ressourcen** zeigt aktuelle Ressourcen in Gruen, **Nutzung** abklingende Besuche in Violett. Fuer die Nutzungsfarbe wird ln(1 + Nutzung) auf der Skala 0 bis 5 verwendet; das verhindert eine fruehe Saettigung der Anzeige. Die Messwerte bleiben unveraendert. Die Grafik Ressourcen und Versorgung zeigt von Anfang an die Summe verfuegbarer Ressourcen pro Person und den mittleren privaten Vorrat. Erlebnisbezogene Grafiken bleiben bis zum ersten Erlebnis bei null; der Status zeigt dann Noch kein Erlebnis. Das Ausrufezeichen markiert den Ort des letzten gesetzten Erlebnisses. Unterschiedliche Ansichten sind unterschiedliche Variablen derselben Welt.

### 3. Prozessuebersicht und Reihenfolge

Zu Beginn jedes Ticks werden die Kontaktlinien des vorigen Schritts entfernt. Dann wachsen Ressourcen nach; Nutzungsspuren klingen um 3 Prozent ab. Bei aktivierten gemeinsamen Spuren klingt auch die oeffentliche Bewertung mit dem eingestellten Vergessensanteil ab. Danach handeln alle Personen einmal in zufaelliger Reihenfolge:

1. Private Bewertungen und der Wert ihrer letzten Nachricht klingen mit dem Vergessensanteil ab.
2. Bei gemeinsamen Spuren hinterlaesst die Person vor dem Ortswechsel ihr Urteil am aktuellen Ort, sofern sie fuer diesen Ort bereits eine eigene oder uebernommene Bewertung besitzt. Mit Rate 0,10 wird der oeffentliche Ruf angeglichen. Die Person waehlt einen freien Ort innerhalb ihrer horizontalen und vertikalen Sichtweite oder bleibt stehen. Bei Gleichstand wird der kuerzeste Sprung gewaehlt, bei erneutem Gleichstand zufaellig. Mit der eingestellten Erkundungswahrscheinlichkeit wird ein zufaelliger Kandidat gewaehlt.
3. Bei eigener Erfahrung schwaecht ein ereignisloser Besuch die private Bewertung des besuchten Orts um 4 Prozent ab.
4. Bei sozialem Lernen wird eine zufaellig ausgewaehlte andere Person aus den moeglichen Kontakten befragt. Im **Nahraum** kommen sie aus drei Zellen Entfernung, im **Beziehungsnetz** aus sechs festen Kontakten unabhaengig von deren Lage. Erst wenn beim gewaehlten Kontakt eine Nachricht mit Betrag ueber 0,01 vorliegt, kommt es zur Uebernahme. Ein unbekanntes Urteil wird uebernommen, ein bekanntes wird mit der Lernrate angeglichen. Auch empfangene Nachrichten koennen weitergegeben werden. Die Lernrate null schaltet Uebernahme und Weitergabe aus.
5. Bei gemeinsamen Spuren lernt die Person mit Rate 0,08 aus der Bewertung ihrer aktuellen Zelle. Eine oeffentliche Spur wird erst beim naechsten Handeln vor dem Verlassen dieses Orts hinterlassen.
6. Die Person erntet bis zu 0,6 Ressourceneinheiten, bezahlt ihren individuellen Bedarf und hinterlaesst einen Besuch.

Der Vorrat einer Person faellt hoechstens auf null. Es gibt in dieser Lehrfassung weder Tod, Geburt, Vererbung noch Handel. Damit bleibt die Personengruppe fuer den Regelvergleich konstant. Die Reihenfolge ist asynchron: Spaeter handelnde Personen treffen auf bereits veraenderte freie Plaetze, Ressourcen und Nachrichten.

### 4. Entwurfskonzepte

**Emergenz:** Raeumliche Konzentrationen und verbreitete Bewertungen werden nicht als Zielmuster vorgegeben. **Anpassung:** Private Bewertungen aendern sich durch eigene Erlebnisse, ereignislose Besuche und Nachrichten. **Interaktion:** Personen konkurrieren um freie Plaetze und gegebenenfalls Ressourcen, geben Nachrichten weiter und beeinflussen gemeinsame Spuren. **Begrenzte Information:** Ressourcen werden nur in der eigenen kreuzfoermigen Sicht betrachtet; soziale Kontakte sind lokal. **Zufall:** Anfangspositionen, Sichtweite, Bedarf, Handlungsreihenfolge, Kontakte und Erkundung werden zufaellig bestimmt. **Beobachtung:** Karten und Zeitreihen zeigen getrennte Modellvariablen.

Die soziale Lernregel ist eine vereinfachte **Weitergabe und Angleichung von Ortsbewertungen**. Sie modelliert weder die ganze Theorie Banduras noch eine Replikation von Axelrods Kulturmodell. Unterschiedliche Erfolgsstrategien oder wechselnde Persoenlichkeitstypen werden hier nicht imitiert. Die Verhaltensaenderung folgt aus veraendertem Wissen in derselben Entscheidungsheuristik.

### 5. Initialisierung

Der Startwert initialisiert den Zufallsgenerator. Bei **Zwei Zentren** bilden zwei analytisch erzeugte Ressourcenberge mit Zentren (-8, 6) und (8, -6), Grundwert 0,4 und Maximum 4 die materielle Umwelt. Bei **Gleich verteilt** hat jede Zelle Kapazitaet 2. Die Anfangsverteilung der Ressourcen ist vorgegeben; die anschliessende Personenverteilung wird nicht zugeteilt. Personen werden zufaellig auf unterschiedliche Zellen gesetzt. Alle privaten und oeffentlichen Bewertungen sowie Nutzungsspuren sind null. Es werden keine externen Dateien oder empirischen Daten eingelesen.

Die Personen werden abwechselnd den Kontaktgruppen A und B zugeordnet. Ihre Startorte sind räumlich zufällig verteilt. Jede Person zieht sechs unterschiedliche Kontakte. Vor jeder Ziehung entscheidet **binnenkontakte**, ob aus der eigenen oder der anderen Gruppe gezogen wird. Die Kontakte sind gerichtet und bleiben beim Bewegen erhalten. Der Monitor **Binnenbindungen im Netz (%)** misst den tatsächlich entstandenen Anteil. Gruppen unterscheiden sich in keiner anderen Regel. Der Schalter zwischen Nahraum und Beziehungsnetz lässt das gezeichnete Netz und die bisherigen Urteile bestehen.

### 6. Eingaben

**Gegenerzählung zum selben Ort** setzt einmal pro Erlebnissituation eine entgegengesetzte Nachricht mit demselben Betrag bei genau einer Person der anderen Kontaktgruppe. Die Person mit der kleinsten Kennung dieser Gruppe wird als vorab festgelegte zweite Quelle verwendet. Ihre aktuelle Position ist dafür unerheblich. Erlebensort und Zeitpunkt des ersten Impulses bleiben die Referenz der Messungen. Der Commander protokolliert den Tick der Gegenerzählung separat. Diese Intervention steht für eine konkurrierende Darstellung des Orts, deren Verbreitung anschließend aus der normalen Kontaktregel folgt.

Eingaben sind die sichtbaren Parameter, die fuenf Regelschalter und ausdruecklich gesetzte Erlebnisse. **Erlebnis setzen** veraendert die private Bewertung genau einer Person am aktuellen Ort und in dessen eingestelltem Bewertungsumfeld. Am Zentrum gilt Rate 1 und der eingestellte Wert; im Umfeld wird der Wert mit exp(-Abstand^2 / (2 x Radius^2)) abgeschwaecht. Bei Radius null wird nur die Zelle des Erlebnisses bewertet. Dies ist eine gesetzte raeumliche Generalisierung des Urteils, keine Veraenderung der materiellen Umwelt. Die Person verbreitet eine Nachricht ueber das Zentrum; Empfangende wenden dieselbe Umfeldregel an. Der Regler bewertungsradius wirkt auf neue Erlebnisse und neue Nachrichten, nicht rueckwirkend auf bestehende Erinnerungen. Es veraendert weder Ressourcen noch oeffentlichen Ruf und erklaert den Ort nicht dauerhaft zur Gefahr. Mehrere Erlebnisse koennen gesetzt werden; die Person behaelt fuer die Weitergabe nur ihre neueste Nachricht. Die Kartenmarkierung und ereignisbezogenen Monitore beziehen sich auf das **letzte** Erlebnis.

### 7. Teilmodelle und Gleichungen

**Ortswahl:** Nutzen = aktuelle Ressourcen / 4 + Bewertungsgewicht x (private Bewertung + aktive oeffentliche Bewertung) + aktives Nutzungsfeedback. Nutzungsfeedback = Praesenzwirkung x ln(1 + Nutzungsintensitaet). Ohne aktiven Schalter ist der entsprechende Term null. Die Gewichtung ist eine transparente Setzung des Lehrmodells.

**Bewertungslernen:** Jede Person fuehrt neben den Werten eine Liste bekannter Orte. Eine erste Information wird bei positiver Lernrate uebernommen; fehlendes Wissen wird nicht als unabhaengige neutrale Gegenerfahrung gewertet. Fuer einen bereits bekannten Ort gilt: neuer Wert = (1 - Lernrate) x alter Wert + Lernrate x Nachricht. Alle Bewertungen werden auf [-1, +1] begrenzt. Werte werden beim Vergessen mit (1 - Vergessensanteil) multipliziert. Ein ereignisloser Besuch ist die eigene Beobachtung 0 mit Rate 0,04. Er bedeutet im Modell eine allmaehliche Relativierung, keinen empirischen Nachweis von Sicherheit.

**Ressourcen:** Mit Knappheit wachsen je Tick hoechstens die eingestellten Einheiten bis zur Zellkapazitaet nach. Die Ernte reduziert die Ressource. Ohne Knappheit wird die Zelle je Tick voll aufgefuellt und die Ernte nicht abgezogen. Die Ernte erhoeht den privaten Vorrat, der Bedarf senkt ihn. Null wird als untere Grenze gesetzt.

**Messgroessen:** Informierte = Personen mit Betrag ihrer privaten Bewertung am letzten Erlebnisort >= 0,10. Private Bewertung = Mittelwert aller privaten Bewertungen dieses Orts; geteilte Bewertung = dessen oeffentlicher Ruf. Nutzung = um 3 Prozent je Tick abklingende Besuche dieses Orts. Ein Wert 0 in der Rufansicht kann fehlende Spuren, Vergessen oder ausgeglichene Bewertungen bedeuten. Die Zahl der Informierten sagt nichts ueber Richtigkeit oder unabhaengige Bestaetigung aus.

**Kontaktgruppen:** Die Kurven verwenden je Gruppe den Anteil ihrer Informierten. **Urteil A / B** mittelt vorzeichenbehaftet über alle Personen der jeweiligen Gruppe. **Fernkontakte** zählt tatsächliche Übernahmen bei mehr als drei Zellen Abstand. **Kontakte A ↔ B** zählt tatsächliche Übernahmen über die Gruppengrenze. Beide Zähler beginnen beim Neustart bei null.

**Versorgung und Nutzung:** Der Vorrats-Gini misst die Ungleichheit der privaten Vorräte (0 bei Gleichverteilung, auch bei lauter Nullvorräten). **Unterdeckung (%)** zählt den Anteil der Personen, bei denen Vorrat plus Ernte im letzten Tick nicht für den Bedarf ausgereicht haben. **Top 10 Nutzung (%)** misst den Anteil der zehn meistgenutzten Zellen an der Summe der abklingenden Nutzungswerte. **Messwerte in Commander** bzw. `messwerte` gibt die Parametrierung, den letzten Impuls und die Indikatoren als semikolongetrennte Zeile aus.

## MODELLVERSUCHE

- **Ohne Weitergabe:** Gleicher Startwert, Regeln bis Erfahrung, 40 Schritte, ein Erlebnis, weitere 160 Schritte. Wer bewertet den Ort?
- **Mit Weitergabe:** Gleicher Anfang, gleiches Vorzeichen und derselbe Erlebniszeitpunkt. Nur Weitergabe zusaetzlich aktivieren. Wie viele Personen bewerten den Ort ohne eigenes Erlebnis? Achtung: Rueckkopplungen koennen spaeter die Kontaktmoeglichkeiten veraendern.
- **Gemeinsame Raumkonstruktion:** Geteilte Bewertung und Nutzungsfeedback einzeln hinzunehmen. Beide veraendern unterschiedliche Mechanismen. Wie unterscheiden sich die private Perspektive, der oeffentliche Ruf und die Nutzungsverteilung?
- **Wandel:** Nach verbreiteter Warnung ein positives Erlebnis setzen oder Weitergabe abschalten. Vorhandenes Wissen bleibt zunaechst erhalten. Beobachtet, ob und wie schnell sich die Ordnung veraendert.
- **Raum und Ausgangslage:** Zwei Zentren mit gleich verteilten Ressourcen vergleichen und mehrere Startwerte verwenden. Eine attraktive Ausgangslandschaft kann selbst schon Konzentration erzeugen.

## LITERATUR UND ZUORDNUNG

- **Epstein, J. M. & Axtell, R. (1996): Growing Artificial Societies.** Grundlage fuer lokale Ressourcensuche, heterogene Agenten und generative Sozialwissenschaft. Uebernommen werden Ideen der Suche und Ressourcennutzung; die Raumwelt ist keine Sugarscape-Replikation. https://www.brookings.edu/books/growing-artificial-societies/
- **Li, J. & Wilensky, U. (2009): Sugarscape 1 Immediate Growback.** Vergleich der Sicht- und Suchregel. Die Unterschiede dieser Lehrfassung sind oben angegeben. https://ccl.northwestern.edu/netlogo/models/Sugarscape1ImmediateGrowback
- **Schelling, T. C. (1971): Dynamic Models of Segregation. Journal of Mathematical Sociology 1(2), 143-186.** Mikroentscheidungen und unbeabsichtigte raeumliche Makromuster. https://doi.org/10.1080/0022250X.1971.9989794
- **Bandura, A. (1977): Social Learning Theory.** Hintergrund fuer die Unterscheidung eigener Erfahrung und Lernen von anderen. Die Nachrichtenregel ist eine eigene formale Vereinfachung. https://search.worldcat.org/title/social-learning-theory/oclc/2635133
- **Axelrod, R. (1997): The Dissemination of Culture: A Model with Local Convergence and Global Polarization. Journal of Conflict Resolution 41(2), 203-226.** Vergleich fuer lokale soziale Beeinflussung und kollektive Muster; keine Uebernahme seiner spezifischen Merkmals- und Aehnlichkeitsregel. https://doi.org/10.1177/0022002797041002001
- **Werlen, B. (1993): Gibt es eine Geographie ohne Raum? Erdkunde 47(4), 241-255.** Geographische Einordnung von Handeln, Bedeutung und Raum. Die Quelle begruendet keine numerische Lernrate. https://doi.org/10.3112/erdkunde.1993.04.01
- **Grimm, V. et al. (2020): The ODD Protocol for Describing Agent-Based and Other Simulation Models.** Struktur der reproduzierbaren Modellbeschreibung. https://doi.org/10.18564/jasss.4259

## AUTORSCHAFT UND LIZENZ

Raumwelt, GISMA Geoinformatik-Basiskurs, 2026. Eigene Implementierung und didaktische Erweiterung. Quellcode und eigene Modellbeschreibung: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/. Die NetLogo-Web-Laufzeit behaelt ihre eigenen Lizenzhinweise. Die getrennt eingebetteten Bibliotheksmodelle besitzen eigene Urheber- und Lizenzangaben.
