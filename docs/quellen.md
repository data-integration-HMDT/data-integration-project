# Quellen

Jede Datenquelle wird hier eingetragen, bevor sie im Code genutzt wird.

| Quelle | URL | Lizenz | Abrufdatum | Genutzt für | Verantwortlich |
|---|---|---|---|---|---|
|ImmoScout24|https://www.immobilienscout24.de| - |---|Mietpreise|Henri Grauer|
|ohne Makler|https://www.ohne-makler.net| - |---|Mietpreise|Henri Grauer|
|Mietspiegel|https://mietspiegeltabelle.de/mietspiegel-koeln/|keine offene Lizenz – © mietspiegeltabelle.de (Zarenga GmbH); laut Impressum Kopien nur für privaten, nicht kommerziellen Gebrauch, sonst schriftliche Zustimmung nötig|2026-12-14|Mietpreise|Henri Grauer|
| Stadt Köln – Stadtteile-Musterbuch 2021 | https://www.stadt-koeln.de/mediaasset/content/pdf23/stadtteile_musterbuch_2021.pdf | | 2026-11-19 | `config/stadtteile.csv` (Nummern, Namen) | D |
| Stadt Köln – Stadtteile Köln (Shapefile, Stand 06/2026) | https://www.offenedaten-koeln.de/dataset/stadtteile-koeln | dl-de/zero-2.0 (laut Portalangabe, vor Abgabe prüfen) | 2026-12-12 | `geo.load_stadtteile()` (Grenzen, Fläche), `data/raw/geo/` | D |
| Stadt Köln – Statistischer Datenkatalog Köln (CSV, 2012–2025, Stand 06.07.2026) | https://offenedaten-koeln.de/dataset/statistischer-datenkatalog-koeln | dl-de/by-2.0 (Namensnennung) – Quellenangabe: „Stadt Köln, Amt für Stadtentwicklung und Statistik“ | 2026-12-12 | `scrapers/demografie.py`: einwohner_anz, alter_18_29_pct, haushalt_groesse_mittel, einpersonen_hh_pct (Jahr 2025, Raumebene Stadtteile) | D |
| Stadt Köln – Grünflächenkataster Köln (Flächentypen) | https://www.offenedaten-koeln.de/dataset/gruenflaechenkataster-koeln-flaechentypen | dl-de/zero-2.0 | 2026-12-08 | `scrapers/gruenflaechen.py` (städtische Grünflächen, 7 Typen) | B |
| Geobasis NRW – ALKIS Tatsächliche Nutzung (OGC API Features) | https://ogc-api.nrw.de/lika/v1/collections/nutzung | dl-de/zero-2.0 | 2026-12-15 | `scrapers/gruenflaechen.py` (Wald, Heide, Park, Grünanlage im 2,5 km Umland + Landesforste) | B |
| KVB – Haltestellen Stadtbahn und Bus | https://www.offenedaten-koeln.de/dataset/haltestellen-stadtbahn-und-bus-kvb-koeln | Datenlizenz Deutschland – Zero – Version 2.0 | 2026-12-12 | `haltestellen_anz`, `haltestellen_pro_km2` | C |

## S-04 KVB-Haltestellen

Direktlink der Rohdatei: https://data.webservice-kvb.koeln/service/opendata/haltestellen/csv

Bedingungen der KVB: https://kvb.koeln/service/open_data.html

Die CSV enthält eine Zeile je Bahnsteig. `XKoordinate` ist die geografische Länge, `YKoordinate` die Breite (EPSG:4326). Der Snapshot vom 12.12.2026 liegt lokal unter `data/raw/oepnv/haltestellen_2026-12-12.csv` und wird nicht ins Git übernommen. `_parse` rechnet nach EPSG:25832 um (Länge zuerst) und fasst alle Bahnsteige mit demselben `Haltestellenbereich` zu einer Haltestelle zusammen.

Gezählt wird nur, was in einem der 86 Stadtteile liegt. Haltestellen des KVB-Netzes außerhalb der Stadtgrenze fallen raus. Ein Stadtteil ohne Haltestelle bleibt 0. Äußere Stadtteile zählen dadurch keine Haltestelle knapp hinter der Grenze mit (Randeffekt, siehe `Notes/note02.txt`).