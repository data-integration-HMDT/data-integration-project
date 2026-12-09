"""Grünflächen-Modul (B): Grünanteil und Distanz zum nächsten Park – Forschungsfrage 1.

Trello: S-03 (Rohdaten), J-02/J-03 (Spatial Join), C-03 (Bereinigung)

Schnittstelle (K-01, Abschnitt 6): run() gibt genau 86 Zeilen zurück,
erste Spalte stadtteil_id (Text), danach nur die SPALTEN dieses Moduls.
Einzeln testen:  python -m scrapers.gruenflaechen
"""
from datetime import date
import logging
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

from config import settings
from scrapers.geo import auf_alle_stadtteile

log = logging.getLogger(__name__)

NAME = "gruenflaechen"
SPALTEN = ["gruen_anteil_pct", "park_distanz_m"]

# In Stufe S noch False, weil _aggregate() erst in Stufe J dazukommt.
FERTIG = False

# Amtliches Grünflächenkataster der Stadt Köln (Lizenz: dl-de/zero-2.0)
GRUEN_URL = "https://www.offenedaten-koeln.de/sites/default/files/distribution/Gruenobjekte_Koeln.zip"
ROHDATEN_ORDNER = settings.RAW / "gruen"


def _download(neu_laden: bool = False) -> Path:
    """Lädt das Grünflächenkataster als ZIP herunter oder nutzt die lokale Datei."""
    # 1. Zielordner anlegen, falls er noch nicht existiert
    ROHDATEN_ORDNER.mkdir(parents=True, exist_ok=True)

    # 2. Prüfen, ob schon eine heruntergeladene Datei da ist (neueste zuerst)
    vorhandene = sorted(ROHDATEN_ORDNER.glob("gruenflaechen_*.zip"), reverse=True)
    if not neu_laden and vorhandene:
        log.info("Nutze vorhandene Rohdaten: %s", vorhandene[0].name)
        return vorhandene[0]

    # 3. Datei mit heutigem Abrufdatum im Namen neu herunterladen
    ziel = ROHDATEN_ORDNER / f"gruenflaechen_{date.today().isoformat()}.zip"
    headers = {"User-Agent": settings.USER_AGENT}

    log.info("Lade Grünflächenkataster Köln herunter -> %s", ziel.name)
    antwort = requests.get(GRUEN_URL, headers=headers, timeout=settings.TIMEOUT_SEKUNDEN)
    antwort.raise_for_status()  # bricht ab, falls der Server einen Fehler (z. B. 404) meldet
    ziel.write_bytes(antwort.content)
    return ziel


def _parse(rohdaten: Path) -> gpd.GeoDataFrame:
    """Liest das Shapefile aus der ZIP-Datei ein und bereitet es für Stufe J vor."""
    # 1. Geodaten direkt aus der ZIP-Datei einlesen
    gdf = gpd.read_file(rohdaten)

    # 2. Ins Meter-Koordinatensystem EPSG:25832 umwandeln
    # (in Grad / EPSG:4326 lassen sich Flächen und Entfernungen nicht in Metern berechnen)
    gdf = gdf.to_crs(settings.CRS)

    # 3. Fehlerhafte Polygone reparieren und Zeilen ohne Geometrie entfernen
    gdf["geometry"] = gdf.geometry.make_valid()
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()

    # 4. Flächentyp-Spalte verständlich benennen und Fläche in m² berechnen
    # (Alle 7 Typen bleiben in Stufe S erhalten – die Auswahl klären wir in C-07)
    gdf = gdf.rename(columns={"Objekttyp_": "typ"})
    gdf["flaeche_m2"] = gdf.geometry.area
    return gdf[["KLRID", "Name", "typ", "flaeche_m2", "geometry"]]


def _aggregate(daten) -> pd.DataFrame:
    """Stufe J (J-02/J-03): Verschneidung mit geo.load_stadtteile() -> 86 Zeilen."""
    raise NotImplementedError("Stufe J: Wird umgesetzt, sobald geo.load_stadtteile() (K-03) vorliegt.")


def run(neu_laden: bool = False) -> pd.DataFrame:
    if FERTIG:
        ergebnis = _aggregate(_parse(_download(neu_laden)))
    else:
        log.warning("%s: Platzhalter – liefert noch leere Werte", NAME)
        ergebnis = pd.DataFrame(columns=["stadtteil_id", *SPALTEN])

    df = auf_alle_stadtteile(ergebnis)[["stadtteil_id", *SPALTEN]]

    settings.INTERIM.mkdir(parents=True, exist_ok=True)
    df.to_csv(settings.INTERIM / f"{NAME}.csv", index=False, encoding="utf-8")
    mit_werten = int(df[SPALTEN].notna().any(axis=1).sum())
    log.info("%s: %d von %d Stadtteilen mit Werten", NAME, mit_werten, len(df))
    return df


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    # Direktlauf zum Prüfen der Rohdaten und Flächen je Typ (Stufe S)
    rohdatei = _download(neu_laden=False)
    gruen = _parse(rohdatei)
    gruen["flaeche_km2"] = gruen["flaeche_m2"] / 1_000_000

    uebersicht = gruen.groupby("typ")["flaeche_km2"].agg(["count", "sum"])
    uebersicht = uebersicht.sort_values("sum", ascending=False)

    print(f"\nZeilen: {len(gruen)} | CRS: {gruen.crs}")
    print(uebersicht.round(2))
    print(f"Gesamtfläche (Rohsumme): {gruen['flaeche_km2'].sum():.2f} km²")
    print(f"Gesamtfläche (vereinigt): {gruen.geometry.union_all().area / 1_000_000:.2f} km²\n")
    print(run().head())
