"""Grünflächen-Modul (B): Grünanteil und Parkdistanz (Forschungsfrage 1).

- Trello: S-03 (Rohdaten), J-02/J-03 (Spatial Join), C-03 (Bereinigung)
- Quellen: Grünflächenkataster Köln + Geobasis NRW (ALKIS Nutzung, 2,5 km Umland)
- Schnittstelle: run() -> 86 Zeilen, erste Spalte stadtteil_id (str), dann SPALTEN
- Test: python -m scrapers.gruenflaechen
"""
from datetime import date
import json
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from shapely import STRtree
from shapely.geometry import Point

from config import settings
from scrapers import geo

log = logging.getLogger(__name__)

NAME = "gruenflaechen"
SPALTEN = ["gruen_anteil_pct", "park_distanz_m"]

FERTIG = True

# Hauptquelle: Grünflächenkataster Köln (dl-de/zero-2.0)
GRUEN_URL = "https://www.offenedaten-koeln.de/sites/default/files/distribution/Gruenobjekte_Koeln.zip"

# Zweitquelle: Geobasis NRW OGC-API (dl-de/zero-2.0) für Umland + Landesforste/Heide
NRW_API_URL = "https://ogc-api.nrw.de/lika/v1/collections/nutzung/items"
NRW_BBOX = "6.73,50.80,7.20,51.11"  # Köln inkl. ca. 2,5 km Puffer
NRW_ABFRAGEN = [
    ("NRW_Wald", {"nutzart": "Wald"}),
    ("NRW_Heide", {"nutzart": "Heide"}),
    ("NRW_Park", {"nutzart": "Sport-, Freizeit- und Erholungsfläche", "bez": "Park"}),
    ("NRW_Grünanlage", {"nutzart": "Sport-, Freizeit- und Erholungsfläche", "bez": "Grünanlage"}),
]

ROHDATEN_ORDNER = settings.RAW / "gruen"

# Filterregeln für das Kölner Kataster (siehe docs/bereinigung.md)
GRUEN_TYPEN = {"ForsteigeneF", "Grünanlage", "Friedhof", "Spielplatz", "Bio_Flächen"}
PARK_TYPEN = {"Grünanlage", "ForsteigeneF"}
RASTER_ABSTAND_M = 250


def _nrw_herunterladen(ziel: Path) -> Path:
    """Lädt Wald-, Heide-, Park- und Grünanlagen-Polygone aus der Geobasis-NRW-API."""
    headers = {"User-Agent": settings.USER_AGENT}
    features = []

    for typ_name, filter_params in NRW_ABFRAGEN:
        url = NRW_API_URL
        params = {"bbox": NRW_BBOX, "limit": 10000, "f": "json", **filter_params}

        while url:
            antwort = requests.get(url, params=params, headers=headers, timeout=60)
            antwort.raise_for_status()
            daten = antwort.json()

            # Nur Geometrie und einheitlichen Typ speichern (hält Datei kompakt)
            for feat in daten.get("features", []):
                if feat.get("geometry"):
                    features.append(
                        {
                            "type": "Feature",
                            "properties": {"typ": typ_name},
                            "geometry": feat["geometry"],
                        }
                    )

            # Nächste Seite über OGC-API-Link abrufen, falls vorhanden
            naechste = [l["href"] for l in daten.get("links", []) if l.get("rel") == "next"]
            url = naechste[0] if naechste else None
            params = None

        log.info("NRW-Abfrage '%s' geladen (gesamt bisher %d Flächen)", typ_name, len(features))

    geojson = {"type": "FeatureCollection", "features": features}
    ziel.write_text(json.dumps(geojson, ensure_ascii=False), encoding="utf-8")
    return ziel


def _download(neu_laden: bool = False) -> dict[str, Path]:
    """Rohdaten (Köln-ZIP + NRW-GeoJSON) laden oder lokale Dateien wiederverwenden."""
    ROHDATEN_ORDNER.mkdir(parents=True, exist_ok=True)
    heute = date.today().isoformat()
    headers = {"User-Agent": settings.USER_AGENT}

    # 1. Kölner Grünflächenkataster
    koeln_vorhanden = sorted(ROHDATEN_ORDNER.glob("gruenflaechen_*.zip"), reverse=True)
    if not neu_laden and koeln_vorhanden:
        pfad_koeln = koeln_vorhanden[0]
        log.info("Nutze vorhandene Rohdaten (Köln): %s", pfad_koeln.name)
    else:
        pfad_koeln = ROHDATEN_ORDNER / f"gruenflaechen_{heute}.zip"
        log.info("Lade Grünflächenkataster Köln herunter -> %s", pfad_koeln.name)
        antwort = requests.get(GRUEN_URL, headers=headers, timeout=settings.TIMEOUT_SEKUNDEN)
        antwort.raise_for_status()
        pfad_koeln.write_bytes(antwort.content)

    # 2. Geobasis NRW Umland + Landesforste/Heide
    nrw_vorhanden = sorted(ROHDATEN_ORDNER.glob("nrw_umland_*.geojson"), reverse=True)
    if not neu_laden and nrw_vorhanden:
        pfad_nrw = nrw_vorhanden[0]
        log.info("Nutze vorhandene Rohdaten (NRW): %s", pfad_nrw.name)
    else:
        pfad_nrw = ROHDATEN_ORDNER / f"nrw_umland_{heute}.geojson"
        log.info("Lade Geobasis NRW (Köln + Umland) herunter -> %s", pfad_nrw.name)
        _nrw_herunterladen(pfad_nrw)

    return {"koeln": pfad_koeln, "nrw": pfad_nrw}


def _datei_einlesen(pfad: Path, quelle: str, typ_spalte: str) -> gpd.GeoDataFrame:
    """Liest eine Geodatei ein, projiziert nach EPSG:25832 und bereinigt Geometrien."""
    gdf = gpd.read_file(pfad).to_crs(settings.CRS)
    gdf["geometry"] = gdf.geometry.make_valid()
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()
    gdf["quelle"] = quelle
    gdf["typ"] = gdf[typ_spalte].astype(str)
    gdf["flaeche_m2"] = gdf.geometry.area
    return gdf[["quelle", "typ", "flaeche_m2", "geometry"]]


def _parse(rohdaten: dict[str, Path]) -> gpd.GeoDataFrame:
    """Kölner Kataster und NRW-Umlanddaten in EPSG:25832 einlesen und kombinieren."""
    koeln = _datei_einlesen(rohdaten["koeln"], quelle="koeln", typ_spalte="Objekttyp_")
    nrw = _datei_einlesen(rohdaten["nrw"], quelle="nrw", typ_spalte="typ")
    kombiniert = pd.concat([koeln, nrw], ignore_index=True)
    return gpd.GeoDataFrame(kombiniert, crs=settings.CRS)


def _mittlere_park_distanz(stadtteil_geom, park_geoms: list, park_index: STRtree) -> float:
    """Mittlerer Abstand (m) eines 250m-Punktrasters im Stadtteil zur nächsten Park-/Waldfläche."""
    min_x, min_y, max_x, max_y = stadtteil_geom.bounds
    punkte = []

    x = min_x + RASTER_ABSTAND_M / 2
    while x <= max_x:
        y = min_y + RASTER_ABSTAND_M / 2
        while y <= max_y:
            punkt = Point(x, y)
            if stadtteil_geom.contains(punkt):
                punkte.append(punkt)
            y += RASTER_ABSTAND_M
        x += RASTER_ABSTAND_M

    # Fallback bei sehr kleinen Stadtteilen ohne Rasterpunkt
    if not punkte:
        punkte = [stadtteil_geom.representative_point()]

    distanzen = []
    for punkt in punkte:
        naechste_idx = park_index.nearest(punkt)
        distanzen.append(punkt.distance(park_geoms[naechste_idx]))
    return sum(distanzen) / len(distanzen)


def _aggregate(daten: gpd.GeoDataFrame) -> pd.DataFrame:
    """Grünanteil (%) und mittlere Park-Distanz (m) je Stadtteil berechnen (J-02/J-03)."""
    stadtteile = geo.load_stadtteile()

    # Relevante Flächen aus beiden Quellen auswählen
    gruen_gdf = daten[(daten["quelle"] == "nrw") | (daten["typ"].isin(GRUEN_TYPEN))].reset_index(drop=True)
    parks_gdf = daten[(daten["quelle"] == "nrw") | (daten["typ"].isin(PARK_TYPEN))].reset_index(drop=True)

    # Räumlicher Index (STRtree) für schnelle Distanzberechnung
    park_geoms = list(parks_gdf.geometry)
    park_index = STRtree(park_geoms)

    zeilen = []
    for _, stadtteil in stadtteile.iterrows():
        geom = stadtteil.geometry

        # Nur schneidende Polygone laden und per union_all() vereinigen (keine Doppelzählung)
        treffer_idx = gruen_gdf.sindex.query(geom, predicate="intersects")
        if len(treffer_idx) > 0 and geom.area > 0:
            gruen_union = gruen_gdf.iloc[treffer_idx].geometry.union_all()
            schnitt = geom.intersection(gruen_union)
            anteil = max(0.0, min(100.0, (schnitt.area / geom.area) * 100))
        else:
            anteil = 0.0

        # Mittlere Distanz zur nächsten Park-/Wald-/Heidefläche (inkl. 2,5 km Umland)
        distanz = _mittlere_park_distanz(geom, park_geoms, park_index)

        zeilen.append(
            {
                "stadtteil_id": str(stadtteil["stadtteil_id"]),
                "gruen_anteil_pct": round(anteil, 2),
                "park_distanz_m": round(distanz, 1),
            }
        )

    return pd.DataFrame(zeilen, columns=["stadtteil_id", *SPALTEN])


def run(neu_laden: bool = False) -> pd.DataFrame:
    if FERTIG:
        ergebnis = _aggregate(_parse(_download(neu_laden)))
    else:
        log.warning("%s: Platzhalter – liefert noch leere Werte", NAME)
        ergebnis = pd.DataFrame(columns=["stadtteil_id", *SPALTEN])

    df = geo.auf_alle_stadtteile(ergebnis)[["stadtteil_id", *SPALTEN]]

    settings.INTERIM.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.INTERIM / f"{NAME}.csv", index=False, encoding="utf-8")
    mit_werten = int(df[SPALTEN].notna().any(axis=1).sum())
    log.info("%s: %d von %d Stadtteilen mit Werten", NAME, mit_werten, len(df))
    return df


def main(neu_laden: bool = False) -> pd.DataFrame:
    """Modul ausführen und Kennzahlen je Stadtteil zurückgeben."""
    df = run(neu_laden=neu_laden)
    print(df.describe().round(2))
    return df


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    print(main().head(10))
