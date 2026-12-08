# Bereinigungsregeln (C-07)

Dokumentation der fachlichen Filter- und Bereinigungsregeln je Modul.

---

## Modul B – Grünflächen (`S-03` / `J-02` / `J-03`)

- **Quelle:** Grünflächenkataster Köln – Flächentypen (`Gruenobjekte_Koeln.zip`, Offene Daten Köln, `dl-de/zero-2.0`, Abrufdatum `2026-12-08`)
- **Umfang:** 2.802 Flächen in `EPSG:25832`, 7 Flächentypen (`Objekttyp_` -> `typ`)
- **Stufe S (`_parse()`):** Alle 7 Typen bleiben vollständig erhalten (kein Informationsverlust)

| Flächentyp (`typ`) | Anzahl | Fläche (km²) | Grünanteil (`gruen_anteil_pct`) | Park-Distanz (`park_distanz_m`) | Begründung |
|---|---:|---:|---|---|---|
| `ForsteigeneF` | 731 | 28,15 | Ja | Ja | Öffentliche Stadtwälder / Naherholung |
| `Grünanlage` | 873 | 20,61 | Ja | Ja | Öffentliche Parks und Grünanlagen |
| `Kleingärten` | 363 | 5,56 | Nein | Nein | Überwiegend privat verpachtet / umzäunt |
| `Friedhof` | 66 | 5,03 | Ja | Nein | Öffentlich zugänglich, in Köln oft parkähnlich genutzt |
| `Sonderflächen` | 77 | 3,40 | Nein | Nein | Sehr heterogen, nicht eindeutig öffentlich zugänglich |
| `Spielplatz` | 665 | 1,48 | Ja | Nein | Öffentlich zugänglich, wohnortnahe Grünfläche |
| `Bio_Flächen` | 27 | 1,21 | Ja | Nein | Naturnahe öffentliche Flächen |
| **Gesamt (Rohsumme)** | **2.802** | **65,44** | **56,07 km²** *(vereinigt, 5 Typen)* | **48,42 km²** *(vereinigt, 2 Typen)* | Vereinigt alle 7 Typen: 64,07 km² |

### Plausibilitätscheck (~47 km² Erholungsfläche Stadt Köln)
- `Grünanlage` + `ForsteigeneF` (1.604 Flächen): **48,76 km²** roh / **48,42 km²** vereinigt (sehr nah an ~47 km²).
- Alle 7 Typen zusammen liegen höher (**65,44 km²** roh / **64,07 km²** vereinigt), da Wald, Friedhöfe und Kleingärten in der amtlichen Flächenstatistik teilweise getrennt geführt werden.
- Vor der Verschneidung mit den Stadtteilen werden überlappende Polygone per `union_all()` vereinigt (Überlappung: ~1,37 km²).
