"""Mieten-Modul (A): Angebotsmieten je Stadtteil – abhängige Variable für alle Forschungsfragen.

Trello: K-04/K-05 (Basis & Quellen), S-01/S-02 (Scraper), J-01 (Zuordnung), C-01/C-02 (Bereinigung)

Quelle: https://mietspiegeltabelle.de/mietspiegel-koeln/ (siehe docs/quellen.md).
Die Seite liefert bereits einen Wert je Stadtteil und Jahr (Kaltmiete in €/m²),
es wird also nichts mehr zum Median verdichtet.

Schnittstelle (K-01, Abschnitt 6): run() gibt genau 86 Zeilen zurück,
erste Spalte stadtteil_id (Text), danach nur die SPALTEN dieses Moduls.
Einzeln testen:  python -m scrapers.mieten
"""
import asyncio
import logging
import re

import pandas as pd

from config import settings
from scrapers.geo import auf_alle_stadtteile, name_zu_id, normalisiere_name

log = logging.getLogger(__name__)

NAME = "mieten"
SPALTEN = ['miete_qm']

URL = "https://mietspiegeltabelle.de/mietspiegel-koeln/"
ROHDATEI = "mieten/mietspiegel-koeln.md"   # relativ zu data/raw/
JAHR = "2026"                              # diese Jahresspalte der Tabelle wird zu miete_qm

# Auf True setzen, sobald _download, _parse und _aggregate fertig sind.
# Bis dahin liefert run() 86 Zeilen mit leeren Werten, damit die Pipeline schon läuft.
FERTIG = True


def _download(neu_laden: bool):
    """Rohdaten holen bzw. vorhandene Datei aus data/raw/mieten/ zurückgeben.

    neu_laden=False: vorhandene Rohdatei nutzen. Fehlt sie (data/raw/ ist nicht in Git),
    wird sie einmal geladen. neu_laden=True: immer neu laden und überschreiben.
    """
    pfad = settings.RAW / ROHDATEI
    if pfad.is_file() and not neu_laden:
        return pfad

    # Erst hier importieren: Crawl4AI wird nur zum Laden gebraucht, nicht zum Auswerten.
    from scrapers import base

    log.info("%s: lade %s", NAME, URL)
    asyncio.run(base.main(URL, ROHDATEI, overwrite=True))
    if not pfad.is_file():
        raise RuntimeError(f"{NAME}: Rohdatei {pfad} wurde nicht geschrieben.")
    return pfad


def _zahl(text: str):
    """'12,75 €' -> 12.75; 'k. A.' oder leer -> None (wird NaN)."""
    text = text.replace("€", "").strip()
    if text in ("", "k. A."):
        return None
    return float(text.replace(".", "").replace(",", "."))


def _parse(rohdaten) -> pd.DataFrame:
    """Stadtteilname und Preis je Jahr aus der Markdown-Tabelle lesen; Zahlen als float (Komma -> Punkt).

    Die Tabelle beginnt mit der Zeile '| Stadtteil | m² in 2022 | …'.
    Zeilen der 86 Stadtteile beginnen mit '- ', die 9 Bezirkszeilen nicht und werden übersprungen.
    """
    zeilen = rohdaten.read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, z in enumerate(zeilen) if z.startswith("| Stadtteil"))
    except StopIteration:
        raise ValueError(f"{NAME}: Stadtteil-Tabelle in {rohdaten} nicht gefunden – Seitenaufbau geändert?")

    def zellen(zeile):
        return [z.strip() for z in zeile.strip().strip("|").split("|")]

    # Kopfzeile: 'm² in 2026' -> '2026'
    jahre = [re.search(r"\d{4}", z).group() for z in zellen(zeilen[start])[1:]]

    daten = []
    for zeile in zeilen[start + 2:]:        # +2: Kopfzeile und Trennzeile '| --- |'
        if not zeile.startswith("|"):
            break
        name, *werte = zellen(zeile)
        if name.startswith("- "):
            daten.append([name[2:].strip(), *map(_zahl, werte)])

    if not daten:
        raise ValueError(f"{NAME}: keine Stadtteil-Zeilen in {rohdaten} gefunden.")
    return pd.DataFrame(daten, columns=["stadtteil_name", *jahre])


def _aggregate(daten) -> pd.DataFrame:
    """Ergebnis: eine Zeile je stadtteil_id mit den SPALTEN.

    Namen mit geo.name_zu_id() / geo.normalisiere_name() den IDs zuordnen (J-01).
    Nicht zugeordnete Namen loggen und an D melden.
    """
    if JAHR not in daten.columns:
        raise ValueError(f"{NAME}: Jahr {JAHR} fehlt in der Tabelle (vorhanden: {list(daten.columns[1:])}).")

    daten = daten.assign(stadtteil_id=daten["stadtteil_name"].map(normalisiere_name).map(name_zu_id()))

    ohne_id = daten.loc[daten["stadtteil_id"].isna(), "stadtteil_name"].tolist()
    if ohne_id:
        log.warning("%s: keine stadtteil_id für %s – Schreibweise in config/stadtteile.csv prüfen (D)", NAME, ohne_id)

    daten = daten.dropna(subset=["stadtteil_id"])
    return daten.rename(columns={JAHR: "miete_qm"})[["stadtteil_id", *SPALTEN]]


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
