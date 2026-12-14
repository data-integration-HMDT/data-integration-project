# Bereinigungsvorschläge (Entscheidungslog C-07)

Hier sammeln wir vorab die fachlichen Entscheidungen zur Datenbereinigung für den gemeinsamen Teamtermin (C-07).

---

## Modul B – Grünflächen (`S-03`)

**Quelle:** Grünflächenkataster Köln – Flächentypen (`Gruenobjekte_Koeln.zip`, Offene Daten Köln, Lizenz `dl-de/zero-2.0`, Abrufdatum `2026-12-08`).  
Der Datensatz umfasst **2.802 Flächen** im Koordinatensystem `EPSG:25832` mit insgesamt 7 Flächentypen (`Objekttyp_`):

| Flächentyp (`typ`) | Anzahl | Fläche (km²) | Vorschlag Grünanteil (`gruen_anteil_pct`) | Vorschlag Park-Distanz (`park_distanz_m`) | Begründung |
|---|---:|---:|---|---|---|
| `ForsteigeneF` | 731 | 28,15 | Ja | Nein (oder diskutieren) | Öffentliche Stadtwälder / Naherholung |
| `Grünanlage` | 873 | 20,61 | Ja | **Ja** | Klassische öffentliche Parks und Grünanlagen |
| `Kleingärten` | 363 | 5,56 | **Nein** | Nein | Überwiegend privat verpachtet / umzäunt |
| `Friedhof` | 66 | 5,03 | Ja (diskutieren) | Nein | In Köln oft parkähnlich genutzt (z. B. Melaten, Südfriedhof), aber keine klassische Freizeitanlage |
| `Sonderflächen` | 77 | 3,40 | **Nein** | Nein | Sehr heterogen, nicht eindeutig öffentlich zugänglich |
| `Spielplatz` | 665 | 1,48 | Ja | Nein | Öffentlich zugänglich, zählt zur wohnortnahen Grünfläche |
| `Bio_Flächen` | 27 | 1,21 | Ja | Nein | Naturnahe öffentliche Flächen |
| **Gesamt (Rohsumme)** | **2.802** | **65,44** | **56,07 km²** *(vereinigt, 5 Typen)* | **20,61 km²** *(Grünanlagen)* | Vereinigt alle 7 Typen: 64,08 km² |

### Plausibilitätscheck gegen ~47 km² Erholungsfläche der Stadt Köln
* Nur `Grünanlage` + `ForsteigeneF` ergeben zusammen **~48,8 km²** – das liegt sehr nah an den rund 47 km² Erholungsfläche der Stadt.
* Die Rohsumme aller 7 Typen (**65,44 km²**, vereinigt **64,08 km²**) liegt darüber, weil im Grünflächenkataster neben Parks auch Stadtwälder (`ForsteigeneF`), Friedhöfe und Kleingärten enthalten sind, die in der amtlichen Flächenstatistik teilweise getrennt ausgewiesen werden.
* Vor der Verschneidung in Stufe J müssen überlappende Polygone mit `union_all()` vereinigt werden (Unterschied Rohsumme vs. vereinigt: ~1,36 km²).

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
