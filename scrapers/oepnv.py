"""ÖPNV-Modul (C): KVB-Haltestellen je Stadtteil – Forschungsfrage 2.

Trello: S-04 (Rohdaten), J-04 (Spatial Join), C-04 (Bereinigung); Rheinseite prüfen: J-05

Schnittstelle (K-01, Abschnitt 6): run() gibt genau 86 Zeilen zurück,
erste Spalte stadtteil_id (Text), danach nur die SPALTEN dieses Moduls.
Einzeln testen:  python -m scrapers.oepnv
"""
import logging
import time
from datetime import date
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
import shapely

from config import settings
from scrapers.geo import auf_alle_stadtteile, load_stadtteile

log = logging.getLogger(__name__)

NAME = "oepnv"
SPALTEN = ['haltestellen_anz', 'haltestellen_pro_km2']

# S-04 und J-04: Download, Parse und Zuordnung auf die 86 Stadtteile.
# Haltestellen außerhalb der Stadtteilgrenzen zählen nicht mit.
FERTIG = True

QUELLE_URL = "https://data.webservice-kvb.koeln/service/opendata/haltestellen/csv"
_SPALTEN_CSV = [
    "Haltestelle",
    "Name",
    "Kurzname",
    "Haltestellenbereich",
    "XKoordinate",
    "YKoordinate",
    "Betriebsbereich",
    "Linien",
]


def _ordner() -> Path:
    ordner = settings.RAW / NAME
    ordner.mkdir(parents=True, exist_ok=True)
    return ordner


def _vorhandene_datei() -> Path | None:
    dateien = sorted(_ordner().glob("haltestellen_*.csv"))
    return dateien[-1] if dateien else None


def _download(neu_laden: bool) -> Path:
    """KVB-CSV nach data/raw/oepnv/ legen und den Pfad zurückgeben.

    Eine Zeile der Datei ist ein Bahnsteig. Abrufdatum steht im Dateinamen.
    neu_laden=False: vorhandene Datei nutzen, nichts herunterladen.
    """
    if not neu_laden:
        vorhanden = _vorhandene_datei()
        if vorhanden is not None:
            log.info("%s: nutze vorhandene Rohdaten %s", NAME, vorhanden.name)
            return vorhanden

    ziel = _ordner() / f"haltestellen_{date.today().isoformat()}.csv"
    letzter_fehler = None
    for versuch in range(1, settings.MAX_VERSUCHE + 1):
        try:
            antwort = requests.get(
                QUELLE_URL,
                headers={"User-Agent": settings.USER_AGENT},
                timeout=settings.TIMEOUT_SEKUNDEN,
            )
            antwort.raise_for_status()
            anfang = antwort.content[:120].decode("utf-8", errors="replace")
            if "Haltestelle" not in anfang or "XKoordinate" not in anfang:
                raise RuntimeError("Antwort ist keine KVB-Haltestellen-CSV")
            ziel.write_bytes(antwort.content)
            log.info("%s: Rohdaten gespeichert nach %s", NAME, ziel.name)
            return ziel
        except (requests.RequestException, RuntimeError, OSError) as fehler:
            letzter_fehler = fehler
            log.warning(
                "%s: Abruf fehlgeschlagen (%s/%s): %s",
                NAME, versuch, settings.MAX_VERSUCHE, fehler,
            )
            if versuch < settings.MAX_VERSUCHE:
                time.sleep(settings.PAUSE_SEKUNDEN * versuch)
    raise RuntimeError(f"KVB-Haltestellen nicht geladen: {letzter_fehler}") from letzter_fehler


def _lies_tabelle(rohdaten) -> pd.DataFrame:
    letzter_fehler = None
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            tabelle = pd.read_csv(rohdaten, sep=";", dtype=str, encoding=encoding)
            break
        except UnicodeDecodeError as fehler:
            letzter_fehler = fehler
    else:
        raise ValueError(f"CSV-Kodierung nicht lesbar: {letzter_fehler}") from letzter_fehler

    tabelle.columns = [str(spalte).strip() for spalte in tabelle.columns]
    fehlend = [spalte for spalte in _SPALTEN_CSV if spalte not in tabelle.columns]
    if fehlend:
        raise ValueError(f"Spalten fehlen in der KVB-CSV: {fehlend}")
    return tabelle


def _linien_zusammen(werte) -> str:
    token = {
        teil
        for text in werte.fillna("")
        for teil in str(text).split()
        if teil
    }

    def schluessel(eintrag: str):
        return (0, int(eintrag)) if eintrag.isdigit() else (1, eintrag)

    return " ".join(sorted(token, key=schluessel))


def _parse(rohdaten) -> gpd.GeoDataFrame:
    """Bahnsteige einlesen, nach EPSG:25832 bringen und je Haltestelle zusammenfassen.

    XKoordinate ist die Länge, YKoordinate die Breite (EPSG:4326).
    Punkte entstehen mit Länge zuerst, dann Breite, und werden sofort nach
    settings.CRS (EPSG:25832) umgerechnet. Gleicher Haltestellenbereich =
    eine Haltestelle (Steige und Richtungen zusammengefasst).
    """
    tabelle = _lies_tabelle(rohdaten)
    tabelle["XKoordinate"] = pd.to_numeric(tabelle["XKoordinate"], errors="coerce")
    tabelle["YKoordinate"] = pd.to_numeric(tabelle["YKoordinate"], errors="coerce")
    ohne_koordinate = tabelle["XKoordinate"].isna() | tabelle["YKoordinate"].isna()
    if ohne_koordinate.any():
        log.warning("%s: %d Zeilen ohne Koordinate verworfen", NAME, int(ohne_koordinate.sum()))
        tabelle = tabelle.loc[~ohne_koordinate].copy()

    ausserhalb = ~tabelle["XKoordinate"].between(6.5, 7.5) | ~tabelle["YKoordinate"].between(50.5, 51.5)
    if not tabelle.empty and ausserhalb.mean() > 0.05:
        raise ValueError(
            "Koordinaten liegen nicht im Kölner Bereich. X muss die Länge sein, Y die Breite."
        )
    if ausserhalb.any():
        log.warning("%s: %d Koordinaten außerhalb des KVB-Raums verworfen", NAME, int(ausserhalb.sum()))
        tabelle = tabelle.loc[~ausserhalb].copy()

    tabelle = tabelle.dropna(subset=["Haltestellenbereich"])
    if tabelle.empty:
        return gpd.GeoDataFrame(
            columns=["haltestellenbereich", "name", "kurzname", "betriebsbereich", "linien", "steig_anz"],
            geometry=[],
            crs=settings.CRS,
        )

    punkte = gpd.GeoDataFrame(
        tabelle,
        geometry=gpd.points_from_xy(
            tabelle["XKoordinate"], tabelle["YKoordinate"], crs=settings.CRS_WGS84
        ),
    ).to_crs(settings.CRS)

    zeilen = []
    for bereich, gruppe in punkte.groupby("Haltestellenbereich", sort=False):
        betriebe = sorted({
            str(wert).strip()
            for wert in gruppe["Betriebsbereich"].dropna()
            if str(wert).strip()
        })
        zeilen.append({
            "haltestellenbereich": str(bereich),
            "name": gruppe["Name"].dropna().iloc[0] if gruppe["Name"].notna().any() else "",
            "kurzname": gruppe["Kurzname"].dropna().iloc[0] if gruppe["Kurzname"].notna().any() else "",
            "betriebsbereich": " ".join(betriebe),
            "linien": _linien_zusammen(gruppe["Linien"]),
            "steig_anz": int(len(gruppe)),
            "geometry": shapely.centroid(shapely.union_all(list(gruppe.geometry))),
        })

    ergebnis = gpd.GeoDataFrame(zeilen, geometry="geometry", crs=settings.CRS)
    if ergebnis["haltestellenbereich"].duplicated().any():
        raise ValueError("Haltestellenbereich kommt nach dem Zusammenfassen doppelt vor")
    log.info(
        "%s: %d Bahnsteige zu %d Haltestellen zusammengefasst",
        NAME, len(punkte), len(ergebnis),
    )
    return ergebnis


def _id_als_text(werte: pd.Series) -> pd.Series:
    """Stadtteilnummern als Text, auch wenn der Join sie zu 101.0 gemacht hat."""
    text = werte.map(lambda wert: pd.NA if pd.isna(wert) else str(wert).strip())
    return text.str.replace(r"\.0$", "", regex=True)


def _aggregate(daten) -> pd.DataFrame:
    """Eine Zeile je stadtteil_id mit haltestellen_anz und haltestellen_pro_km2.

    Zählt die zusammengefassten Haltestellen per Spatial Join auf load_stadtteile().
    0 ist ein echter Wert. Haltestellen außerhalb Kölns zählen nicht.
    Liegt ein Punkt auf der Grenze zweier Stadtteile, zählt er beim kleineren stadtteil_id.
    rechtsrheinisch kommt aus dem Master-Schlüssel und wird hier nicht noch einmal ausgegeben.
    """
    grenzen = load_stadtteile()
    if "stadtteil_id" not in grenzen.columns or "flaeche_km2" not in grenzen.columns:
        raise ValueError("load_stadtteile() braucht die Spalten stadtteil_id und flaeche_km2")
    if grenzen.crs is None:
        raise ValueError("Stadtteilgrenzen haben kein Koordinatensystem")
    if daten.crs is None:
        raise ValueError("Haltestellen haben kein Koordinatensystem")
    if grenzen.crs != daten.crs:
        grenzen = grenzen.to_crs(daten.crs)

    basis = grenzen[["stadtteil_id", "flaeche_km2"]].copy()
    basis["stadtteil_id"] = _id_als_text(basis["stadtteil_id"])
    basis = basis.drop_duplicates("stadtteil_id")

    if daten.empty:
        basis["haltestellen_anz"] = 0
        basis["haltestellen_pro_km2"] = 0.0
        return basis[["stadtteil_id", *SPALTEN]]

    verknuepft = gpd.sjoin(
        daten,
        grenzen[["stadtteil_id", "geometry"]],
        how="left",
        predicate="intersects",
    )
    verknuepft["stadtteil_id"] = _id_als_text(verknuepft["stadtteil_id"])
    ausserhalb = int(verknuepft["stadtteil_id"].isna().sum())
    if ausserhalb:
        log.info("%s: %d Haltestellen liegen außerhalb der Stadtteile", NAME, ausserhalb)

    treffer = verknuepft.dropna(subset=["stadtteil_id"]).copy()
    treffer["stadtteil_id"] = treffer["stadtteil_id"].astype(str)
    grenze = int(treffer["haltestellenbereich"].duplicated().sum())
    if grenze:
        log.warning("%s: %d Haltestellen auf einer Stadtteilgrenze, zählen nur einmal", NAME, grenze)
    treffer = treffer.sort_values(["haltestellenbereich", "stadtteil_id"]).drop_duplicates(
        "haltestellenbereich", keep="first"
    )

    zaehlung = treffer.groupby("stadtteil_id").size()
    basis["haltestellen_anz"] = basis["stadtteil_id"].map(zaehlung).fillna(0).astype(int)
    flaeche = basis["flaeche_km2"].where(basis["flaeche_km2"] > 0)
    basis["haltestellen_pro_km2"] = basis["haltestellen_anz"] / flaeche
    return basis[["stadtteil_id", *SPALTEN]]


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
    print(run().head())
