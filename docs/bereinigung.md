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
