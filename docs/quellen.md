# Quellen

Jede Datenquelle wird hier eingetragen, bevor sie im Code genutzt wird.

| Quelle | URL | Lizenz | Abrufdatum | Genutzt für | Verantwortlich |
|---|---|---|---|---|---|
| Stadt Köln – Stadtteile-Musterbuch 2021 | https://www.stadt-koeln.de/mediaasset/content/pdf23/stadtteile_musterbuch_2021.pdf | | 2026-11-19 | `config/stadtteile.csv` (Nummern, Namen) | D |
| Stadt Köln – Stadtteile Köln (Shapefile, Stand 06/2026) | https://www.offenedaten-koeln.de/dataset/stadtteile-koeln | dl-de/zero-2.0 (laut Portalangabe, vor Abgabe prüfen) | 2026-12-12 | `geo.load_stadtteile()` (Grenzen, Fläche), `data/raw/geo/` | D |
| Stadt Köln – Statistischer Datenkatalog Köln (CSV, 2012–2025, Stand 06.07.2026) | https://offenedaten-koeln.de/dataset/statistischer-datenkatalog-koeln | dl-de/by-2.0 (Namensnennung) – Quellenangabe: „Stadt Köln, Amt für Stadtentwicklung und Statistik“ | 2026-12-12 | `scrapers/demografie.py`: einwohner_anz, alter_18_29_pct, haushalt_groesse_mittel, einpersonen_hh_pct (Jahr 2025, Raumebene Stadtteile) | D |
