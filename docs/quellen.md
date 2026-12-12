# Quellen

Jede Datenquelle wird hier eingetragen, bevor sie im Code genutzt wird.

| Quelle | URL | Lizenz | Abrufdatum | Genutzt für | Verantwortlich |
|---|---|---|---|---|---|
| Stadt Köln – Stadtteile-Musterbuch 2021 | https://www.stadt-koeln.de/mediaasset/content/pdf23/stadtteile_musterbuch_2021.pdf | | 2026-11-19 | `config/stadtteile.csv` (Nummern, Namen) | D |
| Stadt Köln – Stadtteile Köln (Shapefile, Stand 06/2026) | https://www.offenedaten-koeln.de/dataset/stadtteile-koeln | dl-de/zero-2.0 (laut Portalangabe, vor Abgabe prüfen) | 2026-12-12 | `geo.load_stadtteile()` (Grenzen, Fläche), `data/raw/geo/` | D |
