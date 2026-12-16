# Bereinigungsvorschläge (Entscheidungslog C-07)

Hier sammeln wir vorab die fachlichen Entscheidungen zur Datenbereinigung für den gemeinsamen Teamtermin (C-07).

---

## Modul B – Grünflächen (`S-03` / `J-02` / `J-03` / `C-03`)

### 1. Hauptquelle: Grünflächenkataster Köln (Auswahl der 7 Flächentypen)

- **Quelle:** Grünflächenkataster Köln – Flächentypen (`Gruenobjekte_Koeln.zip`, Offene Daten Köln, `dl-de/zero-2.0`, Abrufdatum `2026-12-08`)
- **Umfang:** 2.802 Flächen in `EPSG:25832`, 7 Flächentypen (`Objekttyp_` -> `typ`)

| Flächentyp (`typ`) | Anzahl | Fläche (km²) | Grünanteil (`gruen_anteil_pct`) | Park-Distanz (`park_distanz_m`) | Begründung |
|---|---:|---:|---|---|---|
| `ForsteigeneF` | 731 | 28,15 | Ja | Ja | Öffentliche Stadtwälder / Naherholung |
| `Grünanlage` | 873 | 20,61 | Ja | Ja | Öffentliche Parks und Grünanlagen |
| `Kleingärten` | 363 | 5,56 | Nein | Nein | Überwiegend privat verpachtet / umzäunt |
| `Friedhof` | 66 | 5,03 | Ja | Nein | Öffentlich zugänglich, in Köln oft parkähnlich genutzt (z. B. Melaten, Südfriedhof) |
| `Sonderflächen` | 77 | 3,40 | Nein | Nein | Sehr heterogen, nicht eindeutig öffentlich zugänglich |
| `Spielplatz` | 665 | 1,48 | Ja | Nein | Öffentlich zugänglich, wohnortnahe Grünfläche |
| `Bio_Flächen` | 27 | 1,21 | Ja | Nein | Naturnahe öffentliche Flächen |
| **Gesamt (Rohsumme)** | **2.802** | **65,44** | **56,07 km²** *(vereinigt, 5 Typen)* | **48,42 km²** *(vereinigt, 2 Typen)* | Vereinigt alle 7 Typen: 64,07 km² |

- **Plausibilitätscheck (Köln allein):** `Grünanlage` + `ForsteigeneF` (1.604 Flächen) ergeben vereinigt **48,42 km²** und liegen damit sehr nah an den rund 47 km² Erholungsfläche der Stadt Köln. Überlappungen innerhalb des Katasters (~1,37 km²) werden per `union_all()` bereinigt.

### 2. Erkannte Datenprobleme und Erweiterung um Zweitquelle (Geobasis NRW)

Bei der Auswertung der ersten Ergebnisse aus dem reinen Kölner Grünflächenkataster zeigten sich zwei deutliche Verzerrungen in den äußeren Stadtteilen:

1. **Fehlende nicht-städtische Flächen innerhalb Kölns:** Das Kölner Grünflächenkataster erfasst nur Flächen im Eigentum der Stadt Köln. Große, frei zugängliche Erholungsgebiete wie der **Königsforst** (Landesbetrieb Wald und Holz NRW, z. B. in *Rath/Heumar* und *Eil*) oder die **Wahner Heide** (Naturschutzgebiet, z. B. in *Grengel* und *Libur*) fehlten komplett. Dadurch hatten waldreiche Stadtteile wie *Rath/Heumar* nur 2,76 % Grünanteil.
2. **Randeffekt an der Stadtgrenze:** Das städtische Kataster endet an der Kölner Stadtgrenze. Rand-Stadtteile (*Libur*, *Grengel*, *Roggendorf/Thenhoven*, *Worringen*) erhielten künstlich hohe Werte bei `park_distanz_m` (bis 1.650 m), weil Parks und Wälder direkt hinter der Grenze (u. a. Leverkusen, Bergisch Gladbach, Rösrath, Troisdorf, Pulheim, Dormagen, Hürth) nicht berücksichtigt wurden.

**Geprüfte Alternative (verworfen):**
- **OpenStreetMap (Overpass-API):** Eine Abfrage für Köln inkl. ~2,5 km Umland lief im Test nach 36 s in ein Read-Timeout (`overpass-api.de`). Für eine reproduzierbare Pipeline ohne manuelle Eingriffe ist der Endpunkt zu instabil.

**Gewählte Lösung (Option 1A – Kombination mit Geobasis NRW):**
- **Zweitquelle:** Amtliche OGC-API Features von **Geobasis NRW** (`ALKIS Tatsächliche Nutzung`, `https://ogc-api.nrw.de/lika/v1/collections/nutzung`, Lizenz **`dl-de/zero-2.0`**).
- **Abfragebereich:** Bounding Box um Köln inkl. ca. 2,5 km Umland (`6.73,50.80,7.20,51.11`) für die 4 Kategorien `Wald` (11.345 Flächen), `Heide` (207), `Park` (1.311) und `Grünanlage` (2.764) – zusammen **15.627 Flächen**, lokal gecacht unter `data/raw/gruen/nrw_umland_<datum>.geojson`.
- **Vermeidung von Doppelzählungen:** Beide Quellen werden nach `EPSG:25832` projiziert; je Stadtteil werden alle schneidenden Polygone aus beiden Quellen vor der Flächenberechnung per `union_all()` vereinigt.
- **Laufzeit & Technik:** Für die Distanzberechnung des 250 m-Punktrasters wird ein räumlicher Index (`shapely.STRtree`) genutzt (Gesamtlaufzeit aus lokalem Cache ca. 2,8 s).

### 3. Vorher/Nachher-Vergleich (nur Köln vs. Köln + Geobasis NRW)

| Stadtteil | Grünanteil vorher | Grünanteil nachher | Park-Distanz vorher | Park-Distanz nachher | Einordnung |
|---|---:|---:|---:|---:|---|
| Rath/Heumar (`808`) | 2,76 % | **58,52 %** | 810,6 m | **42,7 m** | Königsforst (Landesforst NRW) erfasst |
| Eil (`705`) | 7,34 % | **72,40 %** | 971,2 m | **30,8 m** | Königsforst / Wahner Heide erfasst |
| Roggendorf/Thenhoven (`611`) | 1,77 % | **37,93 %** | 805,0 m | **162,8 m** | Chorbusch / Umlandwald erfasst |
| Grengel (`709`) | 1,47 % | **14,31 %** | 1.592,8 m | **339,2 m** | Wahner Heide & Umland erfasst |
| Libur (`713`) | 0,22 % | **2,89 %** | 1.650,2 m | **306,5 m** | Angrenzende Wald-/Heideflächen im Umland |
| Worringen (`612`) | 15,73 % | **23,79 %** | 926,3 m | **131,4 m** | Worringer Bruch & Umlandwald erfasst |
| Altstadt/Nord (`103`, Gegenprobe) | 2,91 % | **3,39 %** | 244,2 m | **229,1 m** | Innenstadt nahezu unverändert |
| Ehrenfeld (`401`, Gegenprobe) | 2,86 % | **3,04 %** | 349,5 m | **335,1 m** | Innenstadt nahezu unverändert |
| **Ø alle 86 Stadtteile** | **13,04 %** | **19,25 %** | **259,4 m** | **130,4 m** | Randeffekt-Ausreißer behoben (Max 1.650 m -> 339 m) |

---

## Demografie (D)

Quelle: Statistischer Datenkatalog Köln, Jahr 2025, Raumebene „Stadtteile“ (siehe `quellen.md`).

| Kennzahl | Berechnung | Katalog-Schlüssel |
|---|---|---|
| `einwohner_anz` | Einwohner*innen gesamt | A0025A |
| `alter_18_29_pct` | (18 bis <21 + 21 bis <35) / Einwohner × 100 | A0292A, A0293A, A0025A |
| `haushalt_groesse_mittel` | Einwohner / Haushalte | A0025A, A0267A |
| `einpersonen_hh_pct` | Haushalte mit einer Person / Haushalte × 100 | A0273A, A0267A |

### Offene Entscheidung: Ersatzgröße für Studierende

Die Stadt weist die Altersgruppen 18–20 und 21–34 aus, nicht 18–29. Ein Anteil 18–29 lässt sich daher **nicht** berechnen.
Vorschlag: den Anteil der **18- bis unter 35-Jährigen** verwenden. Er überschätzt den Studierendenanteil etwas (Berufseinsteiger 30–34),
ist aber die engste Abgrenzung, die der Katalog hergibt.
Der Spaltenname `alter_18_29_pct` bleibt vorerst, damit die Schnittstelle stabil ist. Wird der Vorschlag angenommen,
benennen wir die Spalte in `alter_18_34_pct` um (Data Dictionary, Modul, Tests).

### Haushaltsgröße

Der Katalog hat keine fertige durchschnittliche Haushaltsgröße. Einwohner / Haushalte ist eine Näherung
(Personen in Gemeinschaftsunterkünften zählen als Einwohner, aber nicht als Haushalt), für Stadtteil-Vergleiche aber ausreichend.
