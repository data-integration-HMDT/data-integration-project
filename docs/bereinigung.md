# Bereinigungsvorschläge (Entscheidungslog C-07)

Hier sammeln wir vorab die fachlichen Entscheidungen zur Datenbereinigung für den gemeinsamen Teamtermin (C-07).

---

## Modul A – Mieten (`S-01` / `S-02` / `J-01` / `C-01` / `C-02`)

- **Quelle:** mietspiegeltabelle.de – Mietspiegel Köln (`https://mietspiegeltabelle.de/mietspiegel-koeln/`), Abrufdatum `2026-12-14`. Keine offene Lizenz, siehe `quellen.md`.
- **Abruf:** Die Seite wird mit Crawl4AI geladen und unverändert als Markdown unter `data/raw/mieten/mietspiegel-koeln.md` gespeichert.
- **Inhalt der Quelle:** durchschnittliche Kaltmiete in €/m² je Stadtteil, eine Spalte je Jahr (2022–2026). Als Datenbasis nennt die Seite die VALUE Marktdatenbank, Neubau ist nicht enthalten. Die Quelle liefert bereits einen Wert je Stadtteil und Jahr, wir verdichten also nichts selbst (kein eigener Median).

### 1. Bereinigungsschritte

| Schritt | Regel | Begründung |
|---|---|---|
| Zeilenauswahl | Nur die 86 Stadtteilzeilen werden gelesen (in der Tabelle steht `- ` vor dem Namen). Die 9 Bezirkszeilen werden übersprungen. | Bezirkswerte sind Zusammenfassungen. „Chorweiler“ gibt es als Bezirk und als Stadtteil, das Präfix unterscheidet beide eindeutig. |
| Jahr | Nur die Spalte `2026` wird zu `miete_qm`. | Aktuellster Jahreswert. Die älteren Jahre bleiben in der Rohdatei erhalten. |
| Zahlenformat | `12,75 €` wird zu `12.75` (Euro-Zeichen entfernt, Dezimalkomma zu Punkt). | Einheitliches Zahlenformat für die Auswertung. |
| Fehlende Werte | `k. A.` und leere Zellen werden zu einem fehlenden Wert, nicht zu 0. | 0 €/m² wäre ein falscher Messwert. |
| Zuordnung (J-01) | Der Stadtteilname wird vereinheitlicht (Kleinschreibung, Umlaute, Präfix „Köln-“, Schräg- und Bindestriche) und über Namen und Schreibvarianten in `config/stadtteile.csv` der `stadtteil_id` zugeordnet. Namen ohne Treffer werden im Log gemeldet und nicht übernommen. | Die Quelle hat keine Stadtteilnummern. Ein falsch geratener Treffer wäre schlimmer als ein leerer Wert. |
| 86 Zeilen | Das Ergebnis wird an den Master-Schlüssel gehängt. Stadtteile ohne Wert bleiben leer. | Gemeinsame Schnittstelle aller Module. |

### 2. Ergebnis

- **85 von 86 Stadtteilen** haben einen Wert. Alle 86 Stadtteilnamen der Quelle ließen sich zuordnen.
- **Fehlend:** *Libur* (`713`), die Quelle weist für 2026 `k. A.` aus.
- **Wertebereich:** 8,83 €/m² (*Roggendorf/Thenhoven*, `611`) bis 19,52 €/m² (*Neustadt/Süd*, `102`), Median 14,65 €/m², Mittelwert 14,86 €/m².

### 3. Entscheidungen (C-01 / C-02)

- **Keine Umrechnung der Einheit:** Die Quelle liefert bereits Kaltmiete in €/m².
- **Keine Ausreißerbehandlung:** Es werden keine Werte entfernt oder gekappt. Die Spannweite ist für Köln plausibel, und die niedrigen Werte im Bezirk Chorweiler sind Teil dessen, was wir untersuchen wollen.
- **Kein Auffüllen fehlender Werte:** *Libur* bleibt leer und fällt in Auswertungen mit `miete_qm` heraus (n = 85).

### 4. Einschränkungen

- Die Werte sind fertige Durchschnitte eines Drittanbieters und keine selbst erhobenen Einzelangebote. Die Berechnung dahinter können wir nicht im Detail nachprüfen.
- Die Seite nennt keinen Stichtag für ihre Marktdaten. Wir dokumentieren deshalb das Abrufdatum.
- Wegen der fehlenden offenen Lizenz ist die Weitergabe der Spalte `miete_qm` eingeschränkt, siehe `quellen.md` und README.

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

## Modul C – ÖPNV (`S-04` / `J-04` / `C-04`)

- **Quelle:** KVB – Haltestellen Stadtbahn und Bus (Offene Daten Köln, `dl-de/zero-2.0`), Abrufdatum `2026-12-12`, Rohdatei `data/raw/oepnv/haltestellen_2026-12-12.csv`.
- **Inhalt der Quelle:** eine Zeile je Bahnsteig mit Koordinate in `EPSG:4326` (`XKoordinate` = Länge, `YKoordinate` = Breite).

### 1. Bereinigungsschritte

| Schritt | Regel | Begründung |
|---|---|---|
| Einlesen | Semikolon-getrennte CSV, alle Spalten zunächst als Text. Fehlt eine erwartete Spalte, bricht das Modul ab. | Ein geänderter Dateiaufbau soll auffallen und nicht still falsche Werte liefern. |
| Fehlende Koordinaten | Zeilen ohne Koordinate werden verworfen und im Log gezählt. | Ohne Lage ist keine Zuordnung zu einem Stadtteil möglich. |
| Plausibilität der Lage | Koordinaten außerhalb von 6,5–7,5° Länge bzw. 50,5–51,5° Breite werden verworfen. Betrifft das mehr als 5 % der Zeilen, bricht das Modul ab. | Schutz vor vertauschter Länge und Breite. |
| Koordinatensystem | Umrechnung von `EPSG:4326` nach `EPSG:25832`. | Gemeinsamer Raumbezug aller Module, Flächen und Distanzen in Metern. |
| Zusammenfassen | Alle Bahnsteige mit demselben `Haltestellenbereich` gelten als eine Haltestelle (Zeilen ohne `Haltestellenbereich` entfallen). Ihre Lage ist der Schwerpunkt der Bahnsteige. | Sonst zählt eine Haltestelle mit vier Steigen vierfach. |
| Spatial Join (J-04) | Jede Haltestelle wird dem Stadtteil zugeordnet, in dessen Fläche sie liegt. Haltestellen außerhalb der 86 Stadtteile zählen nicht mit. Liegt ein Punkt genau auf einer Grenze, zählt er einmal, beim Stadtteil mit der kleineren `stadtteil_id`. | Jede Haltestelle soll genau einmal gezählt werden. |
| Kennzahlen | `haltestellen_anz` = Anzahl der Haltestellen im Stadtteil. `haltestellen_pro_km2` = `haltestellen_anz` / Stadtteilfläche in km². | Die Dichte macht große und kleine Stadtteile vergleichbar. |
| Null ist ein Wert | Ein Stadtteil ohne Haltestelle bekäme 0 und nicht „fehlend“. | 0 Haltestellen ist eine echte Aussage über die Anbindung. |

### 2. Ergebnis

- **2.143 Bahnsteige** werden zu **895 Haltestellen** zusammengefasst, davon liegen **850** in einem der 86 Stadtteile.
- Jeder Stadtteil hat mindestens eine Haltestelle (Minimum 1, Maximum 26 in *Mülheim*, `901`, Median 9).
- **Dichte:** 0,32 je km² (*Libur*, `713`) bis 10,14 je km² (*Mauenheim*, `502`), Median 2,60 je km².
- Es gibt keine fehlenden Werte.

### 3. Einschränkungen

- **Randeffekt:** Haltestellen knapp hinter der Stadtgrenze zählen nicht mit. Äußere Stadtteile können dadurch etwas schlechter angebunden wirken, als sie es sind (siehe `Notes/note02.txt`). Anders als bei den Grünflächen haben wir hier kein Umland ergänzt.
- **Keine Gewichtung:** Bus- und Stadtbahnhaltestellen zählen gleich. Anzahl der Linien und Takt fließen nicht ein.
- **Nur KVB-Netz:** Halte anderer Betreiber (z. B. S-Bahn) sind nur enthalten, wenn dort auch eine KVB-Haltestelle liegt.

---

## Demografie (D)

Quelle: Statistischer Datenkatalog Köln, Jahr 2025, Raumebene „Stadtteile“ (siehe `quellen.md`).

| Kennzahl | Berechnung | Katalog-Schlüssel |
|---|---|---|
| `einwohner_anz` | Einwohner*innen gesamt | A0025A |
| `alter_18_29_pct` | (18 bis <21 + 21 bis <35) / Einwohner × 100 | A0292A, A0293A, A0025A |
| `haushalt_groesse_mittel` | Einwohner / Haushalte | A0025A, A0267A |
| `einpersonen_hh_pct` | Haushalte mit einer Person / Haushalte × 100 | A0273A, A0267A |

### Entscheidung: Ersatzgröße für Studierende (17.12.2026)

Die Stadt weist die Altersgruppen 18–20 und 21–34 aus, nicht 18–29. Ein Anteil 18–29 lässt sich daher **nicht** berechnen.
**Entscheidung:** Wir verwenden den Anteil der **18- bis unter 35-Jährigen**. Er überschätzt den Studierendenanteil etwas (Berufseinsteiger 30–34),
ist aber die engste Abgrenzung, die der Katalog hergibt.
Der Spaltenname `alter_18_29_pct` bleibt vorerst unverändert, damit Schnittstelle, Tests und der bereitgestellte Datensatz stabil bleiben.
Die Abweichung zwischen Name und Inhalt steht im Data Dictionary. Noch offen ist, ob wir die Spalte später in `alter_18_34_pct` umbenennen
(betrifft Data Dictionary, Modul, Tests, README und Notebook).

### Haushaltsgröße

Der Katalog hat keine fertige durchschnittliche Haushaltsgröße. Einwohner / Haushalte ist eine Näherung
(Personen in Gemeinschaftsunterkünften zählen als Einwohner, aber nicht als Haushalt), für Stadtteil-Vergleiche aber ausreichend.
