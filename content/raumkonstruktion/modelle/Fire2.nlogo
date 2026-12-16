globals [
  front
  glut
  initial-trees
  burned-trees
  first-crossing
  messdaten
  serien-hinweis
]

patches-own [
  tree?
  burn-step
  erreicht?
  stichproben-wald?
  break?
  zone
  zuendung-geprueft?
]

to startup
  setup
end

to setup
  clear-all
  ask patches [
    set tree? random-float 100 < Walddichte
    set zone "wald"
    set break? false
  ]
  set messdaten []
  set serien-hinweis "Noch keine Messreihe"
  unburn-forest
end

to unburn-forest
  set front no-patches
  set glut no-patches
  set burned-trees 0
  set first-crossing -1
  ask patches [ set zuendung-geprueft? false ]
  ask patches [
    set burn-step -1
    grundfarbe
  ]
  aktualisiere-waldbestand
  ; Eine Wiederholung setzt die Laufzeit zurück und lässt Messreihen stehen.
  reset-ticks
  if tabelle-bereit? [ zeichne-messreihe ]
end

to aktualisiere-waldbestand
  set initial-trees count patches with [brennbar?]
end

to-report brennbar?  ; patch
  if break? [ report false ]
  report tree?
end

to grundfarbe  ; patch
  ifelse break? [
    set pcolor brown - 2
  ] [
    if zone = "wald" [ set pcolor ifelse-value tree? [green - 1] [black] ]
    if zone = "aussen" [ set pcolor ifelse-value tree? [cyan - 1] [cyan - 3.5] ]
    if zone = "innen" [ set pcolor gray ]
    if zone = "haus" [ set pcolor blue ]
  ]
end

to ignite-forest-on-the-left
  if ticks > 0 [ stop ]
  zuenden (patches with [pxcor = min-pxcor])
end

to ignite-forest
  if ticks > 0 [ stop ]
  if mouse-down? [
    if mouse-inside? [
      let mitte patch mouse-xcor mouse-ycor
      zuenden ([patches in-radius 2] of mitte)
    ]
  ]
end

to zuenden [kandidaten]
  let neu (kandidaten with [burn-step = -1]) with [brennbar?]
  markiere-brand neu ticks
  set front (patch-set front neu)
end

to markiere-brand [neu zeit]
  ask neu [
    set burn-step zeit
    set pcolor red
  ]
  set burned-trees burned-trees + count neu
  if first-crossing = -1 [
    if any? neu with [pxcor = max-pxcor] [
      set first-crossing zeit
    ]
  ]
end

to go
  if not is-agentset? front [ setup ]
  if not any? front [
    if ticks = 0 [ ignite-forest-on-the-left ]
    if not any? front [ stop ]
  ]
  let urspruenge front
  let versatz ifelse-value Wind? [Windgeschwindigeit * 0.25] [0]
  if versatz > 0 [
    set urspruenge patch-set [
      patch-at-heading-and-distance
        (Wind-Richtung + (random-float 2 - 1) * Wind-Boeigkeit)
        versatz
    ] of front
  ]
  let neu ((vierernachbarn urspruenge) with [burn-step = -1]) with [brennbar?]
  let zaehler-zone (neu with [zone = "aussen"]) with [not zuendung-geprueft?]
  ask zaehler-zone [ set zuendung-geprueft? true ]
  let in-zone zaehler-zone with [random-float 100 < Zuendchance-Zone-2]
  set neu (patch-set (neu with [zone != "aussen"]) in-zone)
  set glut (patch-set glut front)
  ask glut [ set pcolor max (list (red - 3.5) (pcolor - Feuer-zu-Glut)) ]
  set glut glut with [pcolor > red - 3.5]
  markiere-brand neu (ticks + 1)
  set front neu
  tick
  if not any? front [
    ask glut [ set pcolor red - 3.5 ]
    set glut no-patches
  ]
end

to-report vierernachbarn [urspruenge]
  report patch-set [neighbors4] of urspruenge
end

to-report anteil-verbrannt
  report prozent burned-trees initial-trees
end

to-report prozent [zaehler nenner]
  if nenner = 0 [ report 0 ]
  report 100 * zaehler / nenner
end

to-report rand-erreicht?
  report first-crossing >= 0
end

to-report randzeit
  if first-crossing = -1 [ report "–" ]
  report first-crossing
end

to-report brandstatus
  if not is-agentset? front [ report "Wald anlegen" ]
  if any? front [ report "Brandfront vorhanden" ]
  if burned-trees > 0 [ report "Brand erloschen" ]
  let startkante patches with [pxcor = min-pxcor]
  if not any? startkante with [brennbar?] [
    report "Kein Wald an der Startkante"
  ]
  report "Startbereit"
end

to-report tabelle-bereit?
  if not is-list? messdaten [ report false ]
  report not empty? messdaten
end

to-report erreichbare-zellen [wald]
  ; Breitensuche im Vierernachbargraphen. Ohne Wind und bei sicherer
  ; Entzündung entspricht die erreichte Menge der endgültigen Brandfläche.
  ask patches [ set stichproben-wald? false ]
  ask wald [
    set stichproben-wald? true
    set erreicht? false
  ]
  let ebene wald with [pxcor = min-pxcor]
  while [any? ebene] [
    ask ebene [ set erreicht? true ]
    set ebene ((vierernachbarn ebene) with [stichproben-wald?]) with [not erreicht?]
  ]
  report wald with [erreicht?]
end

to-report csv-zeile [spalten]
  report reduce [[a b] -> (word a ";" b)] spalten
end

to draw-forest
  if burned-trees > 0 [ stop ]
  if mouse-down? [
    if mouse-inside? [
      let mitte patch mouse-xcor mouse-ycor
      ask ([patches in-radius 3] of mitte) with [member? zone ["wald" "aussen"]] [
        set tree? true
        grundfarbe
      ]
      aktualisiere-waldbestand
    ]
  ]
end

to draw-firebreak
  if burned-trees > 0 [ stop ]
  if mouse-down? [
    if mouse-inside? [
      let mitte patch mouse-xcor mouse-ycor
      ask [patches in-radius Breite-Brandschneise] of mitte [
        set break? true
        grundfarbe
      ]
      aktualisiere-waldbestand
    ]
  ]
end

to remove-firebreaks
  if burned-trees > 0 [ stop ]
  ask patches with [break?] [
    set break? false
    grundfarbe
  ]
  aktualisiere-waldbestand
end

to draw-property
  if burned-trees > 0 [ stop ]
  if mouse-down? [
    if mouse-inside? [
      setze-haus (patch mouse-xcor mouse-ycor)
    ]
  ]
end

to setze-haus [mitte]
  let aussen max (list 3 Puffer-Zone-1 Puffer-Zone-2)
  let innen max (list 3 Puffer-Zone-1)
  ask [patches in-radius aussen] of mitte [
    let d distance mitte
    ; Überschneidungen behalten die jeweils stärker geschützte Klasse.
    ifelse d <= 3 [
      set zone "haus"
      set tree? false
    ] [
      ifelse d <= innen [
        if zone != "haus" [
          set zone "innen"
          set tree? false
        ]
      ] [
        if zone = "wald" [
          set zone "aussen"
          set tree? random-float 100 < dichte-zone-2
        ]
      ]
    ]
    grundfarbe
  ]
  aktualisiere-waldbestand
end

to-report gepaarter-lauf
  let wald patches with [random-float 100 < Walddichte]
  ; Linke Start- und rechte Zielspalte bleiben in beiden Varianten gleich.
  let innen (wald with [pxcor > min-pxcor]) with [pxcor < max-pxcor]
  let mitte (min-pxcor + max-pxcor) / 2
  let streifen innen with [abs (pxcor - mitte) <= Breite-Brandschneise]
  let anzahl round (count streifen * Streifen-Entnahme / 100)
  let entfernt-im-streifen n-of anzahl streifen
  let entfernt-verteilt n-of anzahl innen
  let basis erreichbare-zellen wald
  let verteilt erreichbare-zellen (wald with [not member? self entfernt-verteilt])
  let gebuendelt erreichbare-zellen (wald with [not member? self entfernt-im-streifen])

  report (list (count wald) anzahl (count basis) (count verteilt) (count gebuendelt)
    (randindikator basis) (randindikator verteilt) (randindikator gebuendelt))
end

to-report randindikator [flaeche]
  report ifelse-value (any? flaeche with [pxcor = max-pxcor]) [1] [0]
end

to messreihe-starten
  set messdaten []
  with-local-randomness [
    foreach (range 1 (Wiederholungen + 1)) [ lauf ->
      random-seed (Serien-Startwert + lauf - 1)
      set messdaten fput (sentence (list lauf Walddichte Breite-Brandschneise Streifen-Entnahme)
        gepaarter-lauf (list (world-width * world-height) Serien-Startwert)) messdaten
    ]
  ]
  set messdaten reverse messdaten
  set serien-hinweis (word Wiederholungen " Waldpaare · Seed " Serien-Startwert)
  zeichne-messreihe
end

to zeichne-messreihe
  set-current-plot "Randdurchquerung nach Eingriff"
  clear-plot
  set-current-plot-pen "Anteil"
  foreach [9 10 11] [ spalte ->
    plotxy (spalte - 9) (100 * mean map [zeile -> item spalte zeile] messdaten)
  ]

  set-current-plot "Gepaarte Brandfläche"
  clear-plot
  set-current-plot-pen "Gleiche Brandfläche"
  plotxy 0 0
  plotxy 100 100
  set-current-plot-pen "Waldpaare"
  foreach messdaten [ zeile ->
    plotxy (prozent (item 7 zeile) (item 4 zeile)) (prozent (item 8 zeile) (item 4 zeile))
  ]
end

to-report mittlere-differenz
  if not tabelle-bereit? [ report "–" ]
  report precision (mean map [zeile ->
    prozent (item 8 zeile - item 7 zeile) (item 4 zeile)
  ] messdaten) 2
end

to messdaten-anzeigen
  clear-output
  if not tabelle-bereit? [ output-print "Zuerst die Eingriffsserie berechnen." stop ]
  output-print (word "Lauf;Dichte_Soll;Streifenradius;Entnahme_im_Streifen_pct;Waldzellen;"
    "Entnommene_Zellen_je_Variante;Brand_Basis;Brand_Verteilt;Brand_Streifen;"
    "Rand_Basis_0_1;Rand_Verteilt_0_1;Rand_Streifen_0_1;Rasterzellen;Serien_Seed")
  foreach messdaten [ zeile -> output-print csv-zeile zeile ]
end

; Copyright 1997 Uri Wilensky. All rights reserved.
; The full copyright notice is in the Information tab.

; Extended code used for this model: Copyright 2010 Bill Teahan.
@#$#@#$#@
GRAPHICS-WINDOW
252
12
764
529
-1
-1
5.0
1
10
1
1
1
0
0
0
1
-50
50
-50
50
1
1
1
ticks
30.0

BUTTON
779
50
994
84
Eingriffe vergleichen
messreihe-starten
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
12
120
46
Neuer Wald
setup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
126
12
235
46
Start / Stopp
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
52
235
86
Wald wiederherstellen
unburn-forest
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
92
235
126
Linke Waldkante zünden
ignite-forest-on-the-left
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
132
235
166
Brandherd zeichnen
ignite-forest
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SWITCH
12
220
235
253
Wind?
Wind?
1
1
-1000

SLIDER
12
258
235
291
Wind-Richtung
Wind-Richtung
0
360
90.0
15
1
°
HORIZONTAL

SLIDER
12
296
235
329
Windgeschwindigeit
Windgeschwindigeit
0
12
4.0
0.5
1
NIL
HORIZONTAL

SLIDER
12
334
235
367
Wind-Boeigkeit
Wind-Boeigkeit
0
90
30.0
5
1
°
HORIZONTAL

MONITOR
252
537
382
582
Waldzellen zu Beginn
initial-trees
0
1
11

MONITOR
388
537
512
582
Brandzellen
burned-trees
0
1
11

MONITOR
518
537
641
582
% Wald verbrannt
anteil-verbrannt
1
1
11

MONITOR
647
537
764
582
Rand erreicht bei Tick
randzeit
0
1
11

SLIDER
779
12
994
45
Wiederholungen
Wiederholungen
5
60
20.0
5
1
NIL
HORIZONTAL

SLIDER
999
12
1214
45
Serien-Startwert
Serien-Startwert
0
9999
42.0
1
1
NIL
HORIZONTAL

MONITOR
999
50
1214
95
Ergebnis der Messreihe
serien-hinweis
0
1
11

SLIDER
12
176
235
209
Walddichte
Walddichte
0
100
60.0
1
1
%
HORIZONTAL

SLIDER
12
372
235
405
Feuer-zu-Glut
Feuer-zu-Glut
0.05
0.3
0.1
0.05
1
NIL
HORIZONTAL

BUTTON
12
425
235
459
Wald zeichnen
draw-forest
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
465
235
499
Brandschneise zeichnen
draw-firebreak
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
12
505
235
539
Brandschneisen entfernen
remove-firebreaks
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SLIDER
12
545
235
578
Breite-Brandschneise
Breite-Brandschneise
1
10
3.0
1
1
NIL
HORIZONTAL

BUTTON
12
590
235
624
Haus und Zonen zeichnen
draw-property
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SLIDER
12
630
235
663
Puffer-Zone-1
Puffer-Zone-1
3
25
7.0
1
1
NIL
HORIZONTAL

SLIDER
12
668
235
701
Puffer-Zone-2
Puffer-Zone-2
4
50
25.0
1
1
NIL
HORIZONTAL

SLIDER
252
590
499
623
dichte-zone-2
dichte-zone-2
0
100
50.0
5
1
%
HORIZONTAL

SLIDER
505
590
764
623
Zuendchance-Zone-2
Zuendchance-Zone-2
0
100
50.0
5
1
%
HORIZONTAL

SLIDER
779
99
994
132
Streifen-Entnahme
Streifen-Entnahme
0
100
55.0
5
1
%
HORIZONTAL

MONITOR
999
99
1214
144
Mittlere Differenz (Prozentpunkte)
mittlere-differenz
2
1
11

PLOT
779
151
1214
381
Randdurchquerung nach Eingriff
0 Basis  ·  1 Verteilt  ·  2 Streifen
Läufe mit Durchquerung (%)
-0.5
2.5
0.0
100.0
false
true
"" ""
PENS
"Anteil" 0.5 1 -13345367 true "" ""

PLOT
779
390
1214
620
Gepaarte Brandfläche
Verteilt (% des Basiswaldes)
Streifen (% des Basiswaldes)
0.0
100.0
0.0
100.0
false
true
"" ""
PENS
"Gleiche Brandfläche" 1 0 -7500403 true "" ""
"Waldpaare" 1 2 -13345367 true "" ""

BUTTON
252
630
475
664
Messdaten anzeigen
messdaten-anzeigen
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

MONITOR
490
628
764
671
Brandstatus
brandstatus
0
1
11

OUTPUT
252
671
1214
812
11

@#$#@#$#@
## Waldbrand und Eingriffe in die Landschaft

Wie in Fire-Simulation-1 breitet sich Feuer auf unverbrannte Waldzellen in der Vierernachbarschaft aus. Ein Tick entspricht einem Ausbreitungsschritt. Die Glut verblasst entsprechend **Feuer-zu-Glut**. Der Regler verändert die Darstellung, nicht die Ausbreitung.

**Start / Stopp** beginnt den Brand an der linken Waldkante, wenn noch kein Brandherd vorhanden ist. Vorher könnt ihr die Landschaft bearbeiten oder einen eigenen Brandherd in die Karte setzen. Nach der Zündung erst **Wald wiederherstellen**, bevor die Landschaft weiterbearbeitet wird. Dabei bleiben Wald, Häuser und Zonen samt Schneisen erhalten. Die bewaldeten, brennbaren Zellen vor dem Start sind der Nenner des Brandanteils. Leere und mehrfach angeklickte Zellen erhöhen den Zähler nicht.

- **Brandschneise zeichnen** überdeckt die betroffenen Zellen mit einer nicht brennbaren Maske. Ihr Radius entspricht **Breite-Brandschneise**. **Brandschneisen entfernen** legt den vorherigen Untergrund frei.
- **Haus und Zonen zeichnen** setzt ein blaues Haus, einen inneren grauen, nicht brennbaren Ring und einen äußeren Puffer. **Dichte-Zone-2** gibt die Besetzungswahrscheinlichkeit im äußeren Ring an. Nur neue Flächen der Zone werden gezogen. Schon gezeichnete Puffer werden beim Anlegen eines weiteren Hauses nicht erneut ausgedünnt.
- Bei natürlichem Feuerkontakt erhält eine brennbare Zelle des äußeren Rings einmal je Lauf eine Zündchance nach **Zündchance Zone 2**. Bei einem erfolglosen Versuch bleibt sie unverbrannt und wird in diesem Lauf nicht erneut geprüft. Manuelle Zündungen definieren gesetzte Brandherde und umgehen diese Chance.

Die Windregel verschiebt vor dem Nachbarschaftskontakt den Ausgangspunkt um ein Viertel des Geschwindigkeitswerts in Rastereinheiten. Die Böigkeit variiert vorher die Richtung. Der Transport kann Lücken überspringen. Das Modell dient der Untersuchung von Mechanismen, nicht der Prognose von Waldbrandgefahr oder der Dimensionierung von Schutzmaßnahmen.

## Gepaarte Eingriffsserie

**Eingriffe vergleichen** zieht unabhängige Waldkarten mit der eingestellten Walddichte für das Raster mit 101 × 101 Zellen. Für jede Karte werden drei Varianten gerechnet. Die Stichproben ändern die Karte des Einzellaufs nicht.

0. **Basis** verwendet die unveränderte Karte.
1. **Verteilt** entfernt Waldzellen aus dem Inneren der Karte, gleichverteilt und ohne Zurücklegen.
2. **Streifen** entfernt exakt dieselbe Zahl an Waldzellen zufällig aus dem mittleren senkrechten Streifen. Dessen Radius entspricht **Breite-Brandschneise**. **Streifen-Entnahme** gibt an, welcher Anteil der Bäume in diesem Streifen entfernt wird. Bei 100 Prozent wird der Streifen vollständig unterbrochen.

Alle drei Varianten beginnen an derselben linken Waldkante, bei Windstille, ohne Häuser und bei sicherer Entzündung. Für jede Variante ermittelt eine Breitensuche die erreichbare Brandfläche. In beiden Eingriffen ist die Zahl entfernter Bäume gleich. Nenner des Brandflächenanteils ist die Zahl der Bäume der jeweiligen Basiskarte.

- **Randdurchquerung nach Eingriff** vergleicht den Anteil der Karten, auf denen das Feuer die rechte Kante erreicht.
- **Gepaarte Brandfläche** markiert je Karte einen Punkt. Auf der x-Achse steht die verteilte Variante, auf der y-Achse der Streifen. Unterhalb der Diagonalen brennt beim Eingriff im Streifen weniger Wald. Die **mittlere Differenz** mittelt den Unterschied Streifen minus verteilt in Prozentpunkten über dieselben Karten.
- **Messdaten anzeigen** gibt die gepaarten Einzelwerte als Tabelle mit Semikolon als Spaltentrenner aus. Im Desktop lässt sich ein Paar je Wiederholung auch über BehaviorSpace berechnen.

Vergleicht einen teilentnommenen Streifen und einen vollständigen Schnitt mit demselben Serien-Startwert. Der Startwert reproduziert die gesamte Serie bei gleichen Einstellungen und derselben Software. Die verschiedenen Eingriffe können bei teilweiser Entnahme Waldketten an unterschiedlichen Stellen treffen. Die Batch-Serie isoliert diese Geometriefrage von Wind und Zündwahrscheinlichkeit.

## Herkunft und Literatur

- Wilensky, U. (1997). [NetLogo Fire](https://ccl.netlogo.org/netlogo/models/Fire). Northwestern University.
- Teahan, W. J. (2010). *Artificial Intelligence: Agents and Environments*. Firebreak-Modell.
- Erweiterung um Wind, Schutzzonen und deutschsprachige Oberfläche durch Rieke Ammoneit, Carina Peter und Chris Reudenbach (2021), nach den Angaben in der Ausgangsdatei.
- Broadbent, S. R. & Hammersley, J. M. (1957). [Percolation processes I. Crystals and mazes](https://doi.org/10.1017/S0305004100032680).

##  COPYRIGHT-HINWEIS
Urheberrecht 1997 Uri Wilensky. Alle Rechte vorbehalten.
Die Erlaubnis, dieses Modell zu verwenden, zu modifizieren oder weiterzugeben, wird hiermit erteilt, vorausgesetzt, dass die beiden folgenden Bedingungen befolgt werden: a) dieser Copyright-Hinweis ist enthalten. b) dieses Modell wird nicht ohne Erlaubnis von Uri Wilensky zu Gewinnzwecken weitergegeben. Wenden Sie sich an Uri Wilensky, um geeignete Lizenzen fuer die Weiterverbreitung zu Erwerbszwecken zu erhalten.
Dieses Modell wurde im Rahmen des Projekts erstellt: CONNECTED MATHEMATICS: MAKING SENSE OF COMPLEX PHENOMENA THROUGH BUILDING OBJECT-BASED PARALLEL MODELS (OBPML). Das Projekt bedankt sich fuer die Unterstuetzung durch die National Science Foundation (Applications of Advanced Technologies Program) - Zuschussnummern RED #9552950 und REC #9632612.
Dieses Modell wurde am MIT Media Lab mit CM StarLogo entwickelt. Siehe Resnick, M. (1994) "Turtles, Termites and Traffic Jams: Explorations in Massively Parallel Microworlds". Cambridge, MA: MIT Press. Angepasst an StarLogoT, 1997, als Teil des Connected Mathematics Project.
Dieses Modell wurde im Rahmen des Projekts in NetLogo umgewandelt: PARTIZIPATIVE SIMULATIONEN: NETWORK-BASED DESIGN FOR SYSTEMS LEARNING IN CLAssROOMS und/oder INTEGRATED SIMULATION AND MODELING ENVIRONMENT. Das Projekt dankt der National Science Foundation (REPP- und ROLE-Programme) fuer ihre Unterstüuezung - Foerderungsnummern REC #9814682 und REC-0126227. Konvertiert von StarLogoT zu NetLogo, 2001.
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

airplane
true
0
Polygon -7500403 true true 150 0 135 15 120 60 120 105 15 165 15 195 120 180 135 240 105 270 120 285 150 270 180 285 210 270 165 240 180 180 285 195 285 165 180 105 180 60 165 15

arrow
true
0
Polygon -7500403 true true 150 0 0 150 105 150 105 293 195 293 195 150 300 150

box
false
0
Polygon -7500403 true true 150 285 285 225 285 75 150 135
Polygon -7500403 true true 150 135 15 75 150 15 285 75
Polygon -7500403 true true 15 75 15 225 150 285 150 135
Line -16777216 false 150 285 150 135
Line -16777216 false 150 135 15 75
Line -16777216 false 150 135 285 75

bug
true
0
Circle -7500403 true true 96 182 108
Circle -7500403 true true 110 127 80
Circle -7500403 true true 110 75 80
Line -7500403 true 150 100 80 30
Line -7500403 true 150 100 220 30

butterfly
true
0
Polygon -7500403 true true 150 165 209 199 225 225 225 255 195 270 165 255 150 240
Polygon -7500403 true true 150 165 89 198 75 225 75 255 105 270 135 255 150 240
Polygon -7500403 true true 139 148 100 105 55 90 25 90 10 105 10 135 25 180 40 195 85 194 139 163
Polygon -7500403 true true 162 150 200 105 245 90 275 90 290 105 290 135 275 180 260 195 215 195 162 165
Polygon -16777216 true false 150 255 135 225 120 150 135 120 150 105 165 120 180 150 165 225
Circle -16777216 true false 135 90 30
Line -16777216 false 150 105 195 60
Line -16777216 false 150 105 105 60

car
false
0
Polygon -7500403 true true 300 180 279 164 261 144 240 135 226 132 213 106 203 84 185 63 159 50 135 50 75 60 0 150 0 165 0 225 300 225 300 180
Circle -16777216 true false 180 180 90
Circle -16777216 true false 30 180 90
Polygon -16777216 true false 162 80 132 78 134 135 209 135 194 105 189 96 180 89
Circle -7500403 true true 47 195 58
Circle -7500403 true true 195 195 58

circle
false
0
Circle -7500403 true true 0 0 300

circle 2
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240

cow
false
0
Polygon -7500403 true true 200 193 197 249 179 249 177 196 166 187 140 189 93 191 78 179 72 211 49 209 48 181 37 149 25 120 25 89 45 72 103 84 179 75 198 76 252 64 272 81 293 103 285 121 255 121 242 118 224 167
Polygon -7500403 true true 73 210 86 251 62 249 48 208
Polygon -7500403 true true 25 114 16 195 9 204 23 213 25 200 39 123

cylinder
false
0
Circle -7500403 true true 0 0 300

dot
false
0
Circle -7500403 true true 90 90 120

face happy
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 255 90 239 62 213 47 191 67 179 90 203 109 218 150 225 192 218 210 203 227 181 251 194 236 217 212 240

face neutral
false
0
Circle -7500403 true true 8 7 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Rectangle -16777216 true false 60 195 240 225

face sad
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 168 90 184 62 210 47 232 67 244 90 220 109 205 150 198 192 205 210 220 227 242 251 229 236 206 212 183

fish
false
0
Polygon -1 true false 44 131 21 87 15 86 0 120 15 150 0 180 13 214 20 212 45 166
Polygon -1 true false 135 195 119 235 95 218 76 210 46 204 60 165
Polygon -1 true false 75 45 83 77 71 103 86 114 166 78 135 60
Polygon -7500403 true true 30 136 151 77 226 81 280 119 292 146 292 160 287 170 270 195 195 210 151 212 30 166
Circle -16777216 true false 215 106 30

flag
false
0
Rectangle -7500403 true true 60 15 75 300
Polygon -7500403 true true 90 150 270 90 90 30
Line -7500403 true 75 135 90 135
Line -7500403 true 75 45 90 45

flower
false
0
Polygon -10899396 true false 135 120 165 165 180 210 180 240 150 300 165 300 195 240 195 195 165 135
Circle -7500403 true true 85 132 38
Circle -7500403 true true 130 147 38
Circle -7500403 true true 192 85 38
Circle -7500403 true true 85 40 38
Circle -7500403 true true 177 40 38
Circle -7500403 true true 177 132 38
Circle -7500403 true true 70 85 38
Circle -7500403 true true 130 25 38
Circle -7500403 true true 96 51 108
Circle -16777216 true false 113 68 74
Polygon -10899396 true false 189 233 219 188 249 173 279 188 234 218
Polygon -10899396 true false 180 255 150 210 105 210 75 240 135 240

house
false
0
Rectangle -7500403 true true 45 120 255 285
Rectangle -16777216 true false 120 210 180 285
Polygon -7500403 true true 15 120 150 15 285 120
Line -16777216 false 30 120 270 120

leaf
false
0
Polygon -7500403 true true 150 210 135 195 120 210 60 210 30 195 60 180 60 165 15 135 30 120 15 105 40 104 45 90 60 90 90 105 105 120 120 120 105 60 120 60 135 30 150 15 165 30 180 60 195 60 180 120 195 120 210 105 240 90 255 90 263 104 285 105 270 120 285 135 240 165 240 180 270 195 240 210 180 210 165 195
Polygon -7500403 true true 135 195 135 240 120 255 105 255 105 285 135 285 165 240 165 195

line
true
0
Line -7500403 true 150 0 150 300

line half
true
0
Line -7500403 true 150 0 150 150

pentagon
false
0
Polygon -7500403 true true 150 15 15 120 60 285 240 285 285 120

person
false
0
Circle -7500403 true true 110 5 80
Polygon -7500403 true true 105 90 120 195 90 285 105 300 135 300 150 225 165 300 195 300 210 285 180 195 195 90
Rectangle -7500403 true true 127 79 172 94
Polygon -7500403 true true 195 90 240 150 225 180 165 105
Polygon -7500403 true true 105 90 60 150 75 180 135 105

plant
false
0
Rectangle -7500403 true true 135 90 165 300
Polygon -7500403 true true 135 255 90 210 45 195 75 255 135 285
Polygon -7500403 true true 165 255 210 210 255 195 225 255 165 285
Polygon -7500403 true true 135 180 90 135 45 120 75 180 135 210
Polygon -7500403 true true 165 180 165 210 225 180 255 120 210 135
Polygon -7500403 true true 135 105 90 60 45 45 75 105 135 135
Polygon -7500403 true true 165 105 165 135 225 105 255 45 210 60
Polygon -7500403 true true 135 90 120 45 150 15 180 45 165 90

square
false
0
Rectangle -7500403 true true 30 30 270 270

square 2
false
0
Rectangle -7500403 true true 30 30 270 270
Rectangle -16777216 true false 60 60 240 240

star
false
0
Polygon -7500403 true true 151 1 185 108 298 108 207 175 242 282 151 216 59 282 94 175 3 108 116 108

target
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240
Circle -7500403 true true 60 60 180
Circle -16777216 true false 90 90 120
Circle -7500403 true true 120 120 60

tree
false
0
Circle -7500403 true true 118 3 94
Rectangle -6459832 true false 120 195 180 300
Circle -7500403 true true 65 21 108
Circle -7500403 true true 116 41 127
Circle -7500403 true true 45 90 120
Circle -7500403 true true 104 74 152

triangle
false
0
Polygon -7500403 true true 150 30 15 255 285 255

triangle 2
false
0
Polygon -7500403 true true 150 30 15 255 285 255
Polygon -16777216 true false 151 99 225 223 75 224

truck
false
0
Rectangle -7500403 true true 4 45 195 187
Polygon -7500403 true true 296 193 296 150 259 134 244 104 208 104 207 194
Rectangle -1 true false 195 60 195 105
Polygon -16777216 true false 238 112 252 141 219 141 218 112
Circle -16777216 true false 234 174 42
Rectangle -7500403 true true 181 185 214 194
Circle -16777216 true false 144 174 42
Circle -16777216 true false 24 174 42
Circle -7500403 false true 24 174 42
Circle -7500403 false true 144 174 42
Circle -7500403 false true 234 174 42

turtle
true
0
Polygon -10899396 true false 215 204 240 233 246 254 228 266 215 252 193 210
Polygon -10899396 true false 195 90 225 75 245 75 260 89 269 108 261 124 240 105 225 105 210 105
Polygon -10899396 true false 105 90 75 75 55 75 40 89 31 108 39 124 60 105 75 105 90 105
Polygon -10899396 true false 132 85 134 64 107 51 108 17 150 2 192 18 192 52 169 65 172 87
Polygon -10899396 true false 85 204 60 233 54 254 72 266 85 252 107 210
Polygon -7500403 true true 119 75 179 75 209 101 224 135 220 225 175 261 128 261 81 224 74 135 88 99

wheel
false
0
Circle -7500403 true true 3 3 294
Circle -16777216 true false 30 30 240
Line -7500403 true 150 285 150 15
Line -7500403 true 15 150 285 150
Circle -7500403 true true 120 120 60
Line -7500403 true 216 40 79 269
Line -7500403 true 40 84 269 221
Line -7500403 true 40 216 269 79
Line -7500403 true 84 40 221 269

x
false
0
Polygon -7500403 true true 270 75 225 30 30 225 75 270
Polygon -7500403 true true 30 75 75 30 270 225 225 270
@#$#@#$#@
NetLogo 6.2.0
@#$#@#$#@
set Wind? false
setup
ignite-forest-on-the-left
repeat 85 [ go ]
@#$#@#$#@
@#$#@#$#@
<experiments>
  <experiment name="Gepaarte Eingriffe" repetitions="100" runMetricsEveryStep="false">
    <setup>random-seed (Serien-Startwert + behaviorspace-run-number)
set messdaten (list gepaarter-lauf)</setup>
    <go>stop</go>
    <metric>first messdaten</metric>
    <metric>item 1 first messdaten</metric>
    <metric>prozent (item 4 first messdaten - item 3 first messdaten) (item 0 first messdaten)</metric>
    <enumeratedValueSet variable="Walddichte"><value value="60"/></enumeratedValueSet>
    <enumeratedValueSet variable="Breite-Brandschneise"><value value="3"/></enumeratedValueSet>
    <enumeratedValueSet variable="Streifen-Entnahme"><value value="55"/></enumeratedValueSet>
    <enumeratedValueSet variable="Serien-Startwert"><value value="42"/></enumeratedValueSet>
  </experiment>
</experiments>
@#$#@#$#@
@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@
