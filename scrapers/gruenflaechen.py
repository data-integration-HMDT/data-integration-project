"""Grünflächen-Modul (B): Grünanteil und Parkdistanz (Forschungsfrage 1).

- Trello: S-03 (Rohdaten), J-02/J-03 (Spatial Join), C-03 (Bereinigung)
- Schnittstelle: run() -> 86 Zeilen, erste Spalte stadtteil_id (str), dann SPALTEN
- Test: python -m scrapers.gruenflaechen
"""
from datetime import date
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from shapely.geometry import Point

from config import settings
from scrapers import geo

log = logging.getLogger(__name__)

NAME = "gruenflaechen"
SPALTEN = ["gruen_anteil_pct", "park_distanz_m"]

FERTIG = True

# Quelle: Grünflächenkataster Köln (dl-de/zero-2.0)
GRUEN_URL = "https://www.offenedaten-koeln.de/sites/default/files/distribution/Gruenobjekte_Koeln.zip"
ROHDATEN_ORDNER = settings.RAW / "gruen"

# Filterregeln laut docs/bereinigung.md (C-07)
GRUEN_TYPEN = {"ForsteigeneF", "Grünanlage", "Friedhof", "Spielplatz", "Bio_Flächen"}
PARK_TYPEN = {"Grünanlage", "ForsteigeneF"}
RASTER_ABSTAND_M = 250


def _download(neu_laden: bool = False) -> Path:
    """Rohdaten als ZIP laden oder lokale Datei wiederverwenden."""
    # Zielordner anlegen
    ROHDATEN_ORDNER.mkdir(parents=True, exist_ok=True)

    # Vorhandene lokale Datei nutzen (neueste zuerst)
    vorhandene = sorted(ROHDATEN_ORDNER.glob("gruenflaechen_*.zip"), reverse=True)
    if not neu_laden and vorhandene:
        log.info("Nutze vorhandene Rohdaten: %s", vorhandene[0].name)
        return vorhandene[0]

    # ZIP-Datei mit Abrufdatum herunterladen
    ziel = ROHDATEN_ORDNER / f"gruenflaechen_{date.today().isoformat()}.zip"
    headers = {"User-Agent": settings.USER_AGENT}

    log.info("Lade Grünflächenkataster Köln herunter -> %s", ziel.name)
    antwort = requests.get(GRUEN_URL, headers=headers, timeout=settings.TIMEOUT_SEKUNDEN)
    antwort.raise_for_status()
    ziel.write_bytes(antwort.content)
    return ziel


def _parse(rohdaten: Path) -> gpd.GeoDataFrame:
    """Shapefile einlesen, nach EPSG:25832 umwandeln und Fläche berechnen."""
    # ZIP einlesen und ins Meter-Koordinatensystem projizieren
    gdf = gpd.read_file(rohdaten)
    gdf = gdf.to_crs(settings.CRS)

    # Ungültige Geometrien reparieren, leere Einträge entfernen
    gdf["geometry"] = gdf.geometry.make_valid()
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()

    # Typ-Spalte umbenennen, Fläche in m² berechnen (alle 7 Typen erhalten)
    gdf = gdf.rename(columns={"Objekttyp_": "typ"})
    gdf["flaeche_m2"] = gdf.geometry.area
    return gdf[["KLRID", "Name", "typ", "flaeche_m2", "geometry"]]


def _mittlere_park_distanz(stadtteil_geom, park_union) -> float:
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

    distanzen = [punkt.distance(park_union) for punkt in punkte]
    return sum(distanzen) / len(distanzen)


def _aggregate(daten: gpd.GeoDataFrame) -> pd.DataFrame:
    """Grünanteil (%) und mittlere Park-Distanz (m) je Stadtteil berechnen (J-02/J-03)."""
    stadtteile = geo.load_stadtteile()

    # Relevante Typen filtern und überlappende Flächen vereinigen
    gruen_gesamt = daten[daten["typ"].isin(GRUEN_TYPEN)].geometry.union_all()
    parks_gesamt = daten[daten["typ"].isin(PARK_TYPEN)].geometry.union_all()

    zeilen = []
    for _, stadtteil in stadtteile.iterrows():
        geom = stadtteil.geometry

        # Grünflächenanteil am Stadtteil (%)
        schnitt = geom.intersection(gruen_gesamt)
        anteil = (schnitt.area / geom.area) * 100 if geom.area > 0 else 0.0
        anteil = max(0.0, min(100.0, anteil))

        # Mittlere Distanz zur nächsten Grünanlage oder Stadtwaldfläche (m)
        distanz = _mittlere_park_distanz(geom, parks_gesamt)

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
