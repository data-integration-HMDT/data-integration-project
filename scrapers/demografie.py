"""Demografie-Modul (D): Alters- und Haushaltsstruktur je Stadtteil – Forschungsfrage 3.

Trello: S-05 (Rohdaten), J-06 (Zuordnung), C-05 (fehlende Werte)

Schnittstelle (K-01, Abschnitt 6): run() gibt genau 86 Zeilen zurück,
erste Spalte stadtteil_id (Text), danach nur die SPALTEN dieses Moduls.
Einzeln testen:  python -m scrapers.demografie
"""
import logging
from datetime import date

import pandas as pd
import requests

from config import settings
from scrapers.geo import auf_alle_stadtteile

log = logging.getLogger(__name__)

NAME = "demografie"
SPALTEN = ['einwohner_anz', 'alter_18_29_pct', 'haushalt_groesse_mittel', 'einpersonen_hh_pct']

# Auf True setzen, sobald _download, _parse und _aggregate fertig sind.
# Bis dahin liefert run() 86 Zeilen mit leeren Werten, damit die Pipeline schon läuft.
FERTIG = True


KATALOG_URL = "https://offenedaten-koeln.de/sites/default/files/uploaded_resources/Stadt_K%C3%B6ln_Statistischer_Datenkatalog_0.csv"
ORDNER = settings.RAW / "demografie"
JAHR = 2025  # neuester Stand im Katalog (2012–2025)

# Spalte im Katalog -> Bedeutung (Schlüssel siehe Beschreibung_Statistischer_Datenkatalog.csv)
KATALOG_SPALTEN = {
    "A0025A": "Einwohner*innen, gesamt",
    "A0292A": "Einwohner*innen 18 bis unter 21 Jahre",
    "A0293A": "Einwohner*innen 21 bis unter 35 Jahre",
    "A0267A": "Haushalte",
    "A0273A": "Haushalte mit einer Person",
}


def _download(neu_laden: bool):
    """Rohdaten holen bzw. vorhandene Datei aus data/raw/demografie/ zurückgeben.

    Statistischer Datenkatalog Köln (Offene Daten Köln) nach data/raw/demografie/ laden,
    Abrufdatum im Dateinamen. neu_laden=False: vorhandene Datei nutzen, nichts herunterladen.
    """
    vorhanden = sorted(ORDNER.glob("datenkatalog_*.csv"))
    if vorhanden and not neu_laden:
        return vorhanden[-1]
    ORDNER.mkdir(parents=True, exist_ok=True)
    ziel = ORDNER / f"datenkatalog_{date.today().isoformat()}.csv"
    log.info("Lade Datenkatalog: %s", KATALOG_URL)
    antwort = requests.get(
        KATALOG_URL, headers={"User-Agent": settings.USER_AGENT}, timeout=settings.TIMEOUT_SEKUNDEN
    )
    antwort.raise_for_status()
    ziel.write_bytes(antwort.content)
    return ziel


def _parse(rohdaten) -> pd.DataFrame:
    """Katalog-CSV einlesen: nur Stadtteile (S_RAUMEBENE 2) im Jahr JAHR, Zahlen als Zahl.

    Semikolon, UTF-8 (mit BOM), Dezimalkomma; „*“ (Wert unterdrückt) wird zu NaN.
    stadtteil_id = S_RAUM als Text.
    """
    roh = pd.read_csv(rohdaten, sep=";", encoding="utf-8-sig", dtype=str)
    roh = roh[(roh["S_RAUMEBENE"] == "2") & (roh["S_JAHR"] == str(JAHR))]
    daten = pd.DataFrame({"stadtteil_id": roh["S_RAUM"].astype(str).str.strip()})
    for spalte in KATALOG_SPALTEN:
        text = roh[spalte].str.strip().replace("*", pd.NA).str.replace(",", ".", regex=False)
        daten[spalte] = pd.to_numeric(text, errors="coerce")
    return daten.reset_index(drop=True)


def _aggregate(daten) -> pd.DataFrame:
    """Ergebnis: eine Zeile je stadtteil_id mit den SPALTEN; Anteile als 0–100.

    - einwohner_anz:           A0025A
    - alter_18_29_pct:         ERSATZ: Anteil 18 bis unter 35 Jahre (A0292A + A0293A) / A0025A,
                               weil die Stadt nur 18–20 und 21–34 ausweist (Begründung: docs/bereinigung.md)
    - haushalt_groesse_mittel: Einwohner / Haushalte (A0025A / A0267A)
    - einpersonen_hh_pct:      Haushalte mit einer Person / Haushalte (A0273A / A0267A)
    """
    d = daten
    ergebnis = pd.DataFrame(
        {
            "stadtteil_id": d["stadtteil_id"],
            "einwohner_anz": d["A0025A"],
            "alter_18_29_pct": (d["A0292A"] + d["A0293A"]) / d["A0025A"] * 100,
            "haushalt_groesse_mittel": d["A0025A"] / d["A0267A"],
            "einpersonen_hh_pct": d["A0273A"] / d["A0267A"] * 100,
        }
    )
    return ergebnis[["stadtteil_id", *SPALTEN]]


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
