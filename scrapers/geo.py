"""Gemeinsame Helfer rund um die Stadtteile (verantwortlich: D).

- lade_schluessel()      Master-Schlüssel aus config/stadtteile.csv
- auf_alle_stadtteile()  bringt jedes Modul-Ergebnis auf genau 86 Zeilen
- normalisiere_name()    vergleicht Stadtteilnamen unabhängig von Umlauten/Schreibweise
- name_zu_id()           Wörterbuch Name/Schreibvariante -> stadtteil_id (für A, J-01)
- load_stadtteile()      Stadtteilgrenzen als GeoDataFrame (K-03)
"""
import logging
import re
import unicodedata
from datetime import date

import geopandas as gpd
import pandas as pd
import requests

from config import settings

log = logging.getLogger(__name__)

GRENZEN_URL = "https://www.offenedaten-koeln.de/sites/default/files/uploaded_resources/Stadtteil_0.zip"
GRENZEN_ORDNER = settings.RAW / "geo"

_ERSETZUNG = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})


def normalisiere_name(name) -> str:
    """'Köln-Altstadt-Süd', 'Altstadt/Süd', 'ALTSTADT SUED' -> 'altstadt sued'."""
    s = unicodedata.normalize("NFC", str(name)).strip().lower().translate(_ERSETZUNG)
    s = re.sub(r"^koeln[\s\-–]+", "", s)
    s = re.sub(r"[/\-–]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def lade_schluessel(mit_varianten: bool = False) -> pd.DataFrame:
    """Master-Schlüssel: stadtteil_id, stadtteil_name, stadtbezirk_id, stadtbezirk_name, rechtsrheinisch."""
    df = pd.read_csv(
        settings.STADTTEILE,
        dtype={"stadtteil_id": str, "stadtbezirk_id": str},
        encoding="utf-8",
    )
    if not mit_varianten:
        df = df.drop(columns=["schreibvarianten"])
    return df


def name_zu_id() -> dict:
    """Normalisierter Name bzw. Schreibvariante -> stadtteil_id."""
    df = lade_schluessel(mit_varianten=True)
    zuordnung = {}
    for sid, name, varianten in zip(df.stadtteil_id, df.stadtteil_name, df.schreibvarianten.fillna("")):
        for n in [name, *varianten.split("|")]:
            if n:
                zuordnung[normalisiere_name(n)] = sid
    return zuordnung


def auf_alle_stadtteile(df: pd.DataFrame) -> pd.DataFrame:
    """Hängt ein Modul-Ergebnis an den Master-Schlüssel an.

    Ergebnis: genau 86 Zeilen; Stadtteile ohne Daten bekommen NaN.
    Bricht ab bei fehlender ID-Spalte, unbekannten IDs oder doppelten IDs.
    """
    if "stadtteil_id" not in df.columns:
        raise ValueError("Spalte 'stadtteil_id' fehlt im Modul-Ergebnis.")
    df = df.copy()
    df["stadtteil_id"] = df["stadtteil_id"].astype(str)
    basis = lade_schluessel()[["stadtteil_id"]]
    unbekannt = sorted(set(df["stadtteil_id"]) - set(basis["stadtteil_id"]))
    if unbekannt:
        raise ValueError(f"Unbekannte stadtteil_id(s): {unbekannt[:10]}")
    return basis.merge(df, on="stadtteil_id", how="left", validate="one_to_one")


def _grenzen_datei(neu_laden: bool = False):
    """Neueste Stadtteil-Zip in data/raw/geo/ (Abrufdatum im Namen); lädt sie, falls nötig."""
    vorhanden = sorted(GRENZEN_ORDNER.glob("stadtteile_*.zip"))
    if vorhanden and not neu_laden:
        return vorhanden[-1]
    GRENZEN_ORDNER.mkdir(parents=True, exist_ok=True)
    ziel = GRENZEN_ORDNER / f"stadtteile_{date.today().isoformat()}.zip"
    log.info("Lade Stadtteilgrenzen: %s", GRENZEN_URL)
    antwort = requests.get(
        GRENZEN_URL, headers={"User-Agent": settings.USER_AGENT}, timeout=settings.TIMEOUT_SEKUNDEN
    )
    antwort.raise_for_status()
    ziel.write_bytes(antwort.content)
    return ziel


def load_stadtteile(neu_laden: bool = False) -> gpd.GeoDataFrame:
    """Stadtteilgrenzen als GeoDataFrame in settings.CRS (EPSG:25832).

    Spalten: stadtteil_id (Text), stadtteil_name, flaeche_km2, geometry.
    Quelle: Offene Daten Köln, „Stadtteile Köln“ (siehe docs/quellen.md).
    """
    roh = gpd.read_file(f"zip://{_grenzen_datei(neu_laden)}")
    gdf = gpd.GeoDataFrame(
        {
            "stadtteil_id": roh["nummer"].astype(str),
            "stadtteil_name": roh["name"],
            "geometry": roh.geometry,
        },
        crs=roh.crs,
    ).to_crs(settings.CRS)
    gdf["flaeche_km2"] = gdf.area / 1_000_000

    if len(gdf) != settings.ANZAHL_STADTTEILE:
        raise ValueError(f"Erwartet {settings.ANZAHL_STADTTEILE} Stadtteile, gefunden {len(gdf)}")
    if set(gdf.stadtteil_id) != set(lade_schluessel().stadtteil_id):
        raise ValueError("stadtteil_id der Grenzen passt nicht zum Master-Schlüssel (config/stadtteile.csv)")
    return gdf[["stadtteil_id", "stadtteil_name", "flaeche_km2", "geometry"]].sort_values("stadtteil_id").reset_index(drop=True)
