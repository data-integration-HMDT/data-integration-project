# Kölner Mietpreise und Lebensqualität: Eine empirische Analyse von Veedel-Strukturen, Infrastruktur und Mietpreisentwicklung

> **Modul:** DIS 3.3 Data Integration • Wintersemester 2026/27  
> **Hochschule:** TH Köln – Technische Hochschule Köln  
> **Dozent:** Prof. Dr. Timo Breuer  
> **Team:** data-integration-HMDT  
> **Status:** Milestone 2: Dataset & World Café (18.12.2026)

---

## 1. Datensatz & Dokumentation (Milestone 2)

Der integrierte Datensatz führt alle vier Datenbereiche auf Ebene der **86 Kölner Stadtteile** zusammen:

* **Datensatz (GitHub):** [data/processed/koeln_stadtteile.csv](./data/processed/koeln_stadtteile.csv) ([Direkt-Download Raw CSV](https://raw.githubusercontent.com/data-integration-HMDT/data-integration-project/main/data/processed/koeln_stadtteile.csv))
* **Versionierte Releases:** [GitHub Releases](https://github.com/data-integration-HMDT/data-integration-project/releases) *(Release `v0.1.0` für Milestone 2)*
* **Data Dictionary (alle 14 Spalten):** [docs/data_dictionary.csv](./docs/data_dictionary.csv)
* **Quellen & Lizenzen:** [docs/quellen.md](./docs/quellen.md)
* **Bereinigungslog & Entscheidungen (C-07):** [docs/bereinigung.md](./docs/bereinigung.md)
* **Notizen (u. a. Randeffekt):** [Notes/note02.txt](./Notes/note02.txt)
* **Pipeline-Notebook:** [notebooks/](./notebooks/)

### Datensatz-Profil
| Eigenschaft | Wert |
| :--- | :--- |
| **Beobachtungseinheit (1 Zeile)** | 1 amtlicher Kölner Stadtteil (`stadtteil_id` `101`–`909`, 3-stelliger Text) |
| **Größe** | **86 Zeilen × 14 Spalten** (5 Schlüssel-/Strukturspalten + 9 Kennzahlen) |
| **Format & Kodierung** | CSV, UTF-8, Komma-getrennt, Dezimalpunkt, fehlende Werte leer (`NaN`) |
| **Zeitstand** | Mieten `2026`, Demografie `2025`, Geodaten & KVB `Dezember 2026` |
| **Fehlende Werte** | `1` von `774` Kennzahl-Zellen (`miete_qm` für *Libur* (`713`), in Quelle `k. A.`) |
| **Automatisierte Prüfungen** | `pytest` (**25 / 25 Tests bestanden**) |

---

## 2. Projektübersicht & Forschungsfragen

Der Wohnungsmarkt in Köln steht wie in vielen deutschen Großstädten unter erheblichem Druck. Ziel dieses Projekts ist es, offene Verwaltungs-, Verkehrs- und Geodaten der Stadt Köln bzw. des Landes NRW mit aktuellen Stadtteil-Mietdaten über eine reproduzierbare Data-Pipeline zu verknüpfen und statistisch auszuwerten.

* **Forschungsfrage 1 (Grünflächen & Naherholung):**  
  *Besteht ein statistisch signifikanter positiver Zusammenhang zwischen dem Anteil an öffentlichen Grünflächen (bzw. der mittleren Distanz zu Park- und Waldflächen) eines Kölner Stadtteils und dem durchschnittlichen Quadratmetermietpreis?*
* **Forschungsfrage 2 (ÖPNV-Infrastruktur & Rheinufer-Effekt):**  
  *In welchem Maße lässt sich die Varianz der Stadtteilmieten durch die Dichte des KVB-Netzes (Haltestellen pro km²) erklären, und bleibt das Preisgefälle zwischen links- und rechtsrheinischen Veedeln auch nach Kontrolle der Verkehrsanbindung signifikant bestehen?*
* **Forschungsfrage 3 (Demografie & Sozialstruktur):**  
  *Welcher Zusammenhang besteht zwischen soziodemografischen Stadtteilmerkmalen (Anteil 18- bis unter 35-Jähriger, durchschnittliche Haushaltsgröße, Anteil Einpersonenhaushalte) und den Mietpreisen im Vergleich zur Infrastruktur?*

---

## 3. Datenquellen & Lizenzen

Alle genutzten Quellen sind mit URL, Lizenz und Abrufdatum in [docs/quellen.md](./docs/quellen.md) dokumentiert. Rohdaten werden unverändert mit Abrufdatum unter `data/raw/` gespeichert (per `.gitignore` lokal gehalten und per Code reproduzierbar nachladbar):

| Quelle | Bereich / Merkmale | Abrufart | Lizenz | Modul |
| :--- | :--- | :--- | :--- | :---: |
| **Stadt Köln – Stadtteile** ([Offene Daten Köln](https://www.offenedaten-koeln.de/dataset/stadtteile-koeln)) | Amtliche Grenzen & Flächen aller 86 Stadtteile | ZIP-Download (Shapefile) | `dl-de/zero-2.0` | D (`geo.py`) |
| **Stadt Köln – Statistischer Datenkatalog** ([Offene Daten Köln](https://offenedaten-koeln.de/dataset/statistischer-datenkatalog-koeln)) | Einwohner, Altersgruppen (18–34 J.), Haushalte (Stand 2025) | CSV-Download | `dl-de/by-2.0` *(Namensnennung: Stadt Köln, Amt für Stadtentwicklung und Statistik)* | D (`demografie.py`) |
| **Stadt Köln – Grünflächenkataster** ([Offene Daten Köln](https://www.offenedaten-koeln.de/dataset/gruenflaechenkataster-koeln-flaechentypen)) | 2.802 städtische Grünflächen (7 Flächentypen) | ZIP-Download (Shapefile) | `dl-de/zero-2.0` | B (`gruenflaechen.py`) |
| **Geobasis NRW – ALKIS Tatsächliche Nutzung** ([OGC API Features](https://ogc-api.nrw.de/lika/v1/collections/nutzung)) | 15.627 Wald-, Heide-, Park- & Grünflächen im ~2,5 km Umland inkl. Königsforst & Wahner Heide | OGC REST API (GeoJSON) | `dl-de/zero-2.0` | B (`gruenflaechen.py`) |
| **KVB – Haltestellen Stadtbahn & Bus** ([Offene Daten Köln](https://www.offenedaten-koeln.de/dataset/haltestellen-stadtbahn-und-bus-kvb-koeln)) | 2.143 Bahnsteige → 895 Haltestellen (850 im Stadtgebiet) | CSV-Download | `dl-de/zero-2.0` | C (`oepnv.py`) |
| **mietspiegeltabelle.de** ([Mietspiegel Köln](https://mietspiegeltabelle.de/mietspiegel-koeln/)) | Kaltmieten (€/m²) je Stadtteil (Stand 2026) | Web Scraping (`Crawl4AI`, `robots.txt` ohne Einschränkung) | **Keine offene Lizenz** – reguläres deutsches Urheberrecht (laut Impressum nur privater, nicht-kommerzieller Gebrauch) | A (`mieten.py`) |

> [!NOTE]
> **Lizenzhinweis zur Weiterverwendung:** Die aus offenen Quellen abgeleiteten Spalten (Grünflächen, ÖPNV, Demografie, Stadtteilgrenzen) stammen unter `dl-de/zero-2.0` bzw. `dl-de/by-2.0` (mit Namensnennung Stadt Köln). Die Spalte `miete_qm` stammt aus einer nicht-offen lizenzierten Webquelle und wird ausschließlich im nicht-kommerziellen Hochschulkontext verwendet; eine offene Weiterveröffentlichung (z. B. via Zenodo unter CC BY) erfolgt für diese Spalte nicht ohne Zustimmung des Rechteinhabers.

---

## 4. Reproduzierbarkeit (Quickstart)

Der gesamte Datensatz lässt sich mit einem Skript aus den Rohquellen neu erzeugen:

```bash
# 1. Virtuelle Umgebung einrichten und Pakete installieren
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
crawl4ai-setup                     # einmalig: Browser für Crawl4AI laden

# 2. Pipeline ausführen (erzeugt data/processed/koeln_stadtteile.csv)
python pipeline.py                 # nutzt vorhandene Rohdaten bzw. lädt fehlende einmalig
python pipeline.py --neu-laden     # lädt bzw. scrapt alle Rohdaten neu

# 3. Schnittstellen- und Datenvalidierung ausführen
pytest
```

Details zum Git-Workflow und den Review-Regeln im Team stehen in [CONTRIBUTING.md](./CONTRIBUTING.md).

---

## 5. Projekt-Roadmap

```mermaid
flowchart LR
    A["Block 1: Roadmap<br/><b>13.11.2026</b><br/>Thema & Daten"] --> B["Block 2: Dataset<br/><b>18.12.2026</b><br/>Scraping & Pipeline"]
    B --> C["Block 3: Analysis<br/><b>22./25.01.2027</b><br/>Hypothesen & Präsentation"]
```

### Meilenstein 1: Roadmap (13.11.2026) – *Abgeschlossen*
- [x] Teambildung und Einrichtung des gemeinsamen GitHub-Repositories
- [x] Themenfindung (Kölner Mietpreise & Veedel-Infrastruktur) und drei quantitative Forschungsfragen
- [x] Recherche und Lizenzprüfung der Open-Data-Quellen und Scraping-Möglichkeiten
- [x] Initialisierung der Repository-Struktur und Dokumentation der Roadmap

### Meilenstein 2: Datensatz & Pipeline (18.12.2026 – World Café) – *Abgeschlossen*
- [x] **Web Scraping & Datenabruf:** Alle vier Module (`mieten.py`, `gruenflaechen.py`, `oepnv.py`, `demografie.py`) + gemeinsamer Basis-Scraper (`base.py`) umgesetzt
- [x] **Integration & Spatial Joins:** Master-Schlüssel (`config/stadtteile.csv`), `geo.load_stadtteile()` in `EPSG:25832`, 1:1-Merge über `pipeline.py`
- [x] **Data Cleaning & Validierung:** Bereinigungsregeln in `docs/bereinigung.md` (inkl. Geobasis-NRW-Umland gegen Randeffekt), 25/25 `pytest`-Tests grün
- [x] **World Café (18.12.2026):** Gesamtdatensatz `data/processed/koeln_stadtteile.csv`, `docs/data_dictionary.csv` und Pipeline-Notebook bereitgestellt

### Meilenstein 3: Datenanalyse & Präsentation (22.01.2027 / Prüfung: 25.01.2027)
- [ ] **08.01.2027 (Hypothesis Testing):** Deskriptive Statistik, Korrelationsanalysen, Signifikanztests (links- vs. rechtsrheinisch) und Regressionsmodell
- [ ] **15.01.2027 (Visualisierung):** Kartografische Visualisierungen (Choropleth-Karten der Kölner Veedel) und Diagramme
- [ ] **22.01.2027 (Code-Freeze):** Vollständige Dokumentation, Reproduzierbarkeits-Check und finaler Stand bis 23:59 Uhr
- [ ] **25.01.2027 (Prüfung):** Live-Demo des Jupyter Notebooks und Abschlusspräsentation

---

## 6. Repository-Struktur

```text
data-integration-project/
├── config/
│   ├── settings.py             # Zentrale Pfade, CRS (EPSG:25832 / 4326) und Abruf-Limits
│   └── stadtteile.csv          # Master-Schlüssel aller 86 Stadtteile inkl. Schreibvarianten
├── data/
│   ├── raw/                    # Unveränderte Rohdaten (lokal gecacht, nicht in Git)
│   ├── interim/                # Modul-Zwischenergebnisse (nicht in Git)
│   └── processed/
│       └── koeln_stadtteile.csv  # Finaler integrierter Datensatz (86 × 14)
├── docs/
│   ├── bereinigung.md          # Bereinigungslog & fachliche Entscheidungen (C-07)
│   ├── data_dictionary.csv     # Beschreibung, Einheiten & Berechnung aller 14 Spalten
│   ├── pull_request_template.md
│   └── quellen.md              # Vollständiges Quellen- und Lizenzverzeichnis
├── notebooks/                  # Jupyter Notebooks (Pipeline-Demo, EDA & Analyse)
├── Notes/                      # Projektnotizen (u. a. Randeffekt-Analyse)
├── scrapers/                   # Modulare Scraper (base, geo, mieten, gruenflaechen, oepnv, demografie)
├── test/                       # Automatisierte Tests (pytest: Schnittstelle, Geo, ÖPNV, Demografie)
├── pipeline.py                 # Zentrale Pipeline (erzeugt data/processed/koeln_stadtteile.csv)
├── requirements.txt            # Python-Abhängigkeiten
├── CONTRIBUTING.md             # Git-Workflow und Review-Regeln
└── README.md                   # Projektübersicht, Datensatz-Links und Roadmap
```

---

## 7. Team & Mitwirkende

* **Gruppe:** `data-integration-HMDT`
* **Mitglieder:**
  * Timo Busch ([@timobsc](https://github.com/timobsc)) – Modul B (Grünflächen)
  * Henri Grauer ([@henrigrauer](https://github.com/henrigrauer)) – Modul A (Mieten & `base.py`)
  * Marvin Küverling ([@mkueverling](https://github.com/mkueverling)) – Modul D (Demografie, Grenzen & Pipeline)
  * Ibrahim Dhaker ([@TOUNSI-db](https://github.com/TOUNSI-db)) – Modul C (ÖPNV & Rheinseite)
