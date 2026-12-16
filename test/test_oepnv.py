"""Stufe S und die Zähllogik von Stufe J für die KVB-Haltestellen."""
from pathlib import Path

import geopandas as gpd
import pytest
import shapely

from config import settings
from scrapers import oepnv
from scrapers.geo import lade_schluessel

_CSV = """Haltestelle;Name;Kurzname;Haltestellenbereich;XKoordinate;YKoordinate;Betriebsbereich;Linien
111;Heumarkt;HMG;1;6.96046;50.93576;STRAB;1 7 9
121;Heumarkt;HMG;1;6.96040;50.93551;BUS;106
211;Neumarkt;NEU;2;6.94811;50.93576;STRAB;1 7
"""


def _schreibe_csv(ordner: Path) -> Path:
    ordner.mkdir(parents=True, exist_ok=True)
    datei = ordner / "haltestellen_2026-12-12.csv"
    datei.write_text(_CSV, encoding="utf-8")
    return datei


def test_download_nutzt_vorhandene_datei(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "RAW", tmp_path)

    def nicht_abrufen(*args, **kwargs):
        raise AssertionError("vorhandene Rohdaten dürfen nicht neu geladen werden")

    monkeypatch.setattr(oepnv.requests, "get", nicht_abrufen)
    datei = _schreibe_csv(tmp_path / "oepnv")
    assert oepnv._download(False) == datei


def test_parse_fasst_steige_zusammen(tmp_path):
    datei = _schreibe_csv(tmp_path)
    haltestellen = oepnv._parse(datei)

    assert len(haltestellen) == 2
    assert haltestellen.haltestellenbereich.is_unique
    assert haltestellen.crs == settings.CRS
    assert haltestellen.geometry.x.min() > 1000
    assert haltestellen.geometry.y.min() > 1_000_000

    heumarkt = haltestellen.loc[haltestellen.name == "Heumarkt"].iloc[0]
    assert heumarkt.steig_anz == 2
    assert heumarkt.betriebsbereich == "BUS STRAB"
    assert heumarkt.linien == "1 7 9 106"


def test_aggregate_null_ist_echter_wert(monkeypatch):
    grenzen = gpd.GeoDataFrame(
        {"stadtteil_id": ["101", "102"], "flaeche_km2": [1.0, 2.0]},
        geometry=[shapely.box(0, 0, 10, 10), shapely.box(20, 20, 30, 30)],
        crs=settings.CRS,
    )
    monkeypatch.setattr(oepnv, "load_stadtteile", lambda: grenzen)
    punkte = gpd.GeoDataFrame(
        {
            "haltestellenbereich": ["1", "2", "3"],
            "name": ["Innen", "Auch innen", "Draußen"],
        },
        geometry=gpd.points_from_xy([5, 6, 100], [5, 6, 100], crs=settings.CRS),
    )

    ergebnis = oepnv._aggregate(punkte)

    assert list(ergebnis.columns) == ["stadtteil_id", *oepnv.SPALTEN]
    assert list(ergebnis.stadtteil_id) == ["101", "102"]
    innen = ergebnis.loc[ergebnis.stadtteil_id == "101"].iloc[0]
    leer = ergebnis.loc[ergebnis.stadtteil_id == "102"].iloc[0]
    assert innen.haltestellen_anz == 2
    assert innen.haltestellen_pro_km2 == 2
    assert leer.haltestellen_anz == 0
    assert leer.haltestellen_pro_km2 == 0


def test_rheinseite_porz_kalk_muelheim_und_deutz():
    """J-05: rechtsrheinisch bleibt im Master-Schlüssel, das Modul gibt sie nicht noch einmal aus."""
    schluessel = lade_schluessel()
    rechts = schluessel.stadtbezirk_name.isin(["Porz", "Kalk", "Mülheim"]) | (
        schluessel.stadtteil_name == "Deutz"
    )
    assert set(schluessel.loc[rechts, "rechtsrheinisch"].astype(int)) == {1}
    assert set(schluessel.loc[~rechts, "rechtsrheinisch"].astype(int)) == {0}
    assert "rechtsrheinisch" not in oepnv.SPALTEN


def test_echte_rohdaten_ohne_doppelte_haltestellen():
    dateien = sorted((settings.RAW / "oepnv").glob("haltestellen_*.csv"))
    if not dateien:
        pytest.skip("keine lokale KVB-Rohdatei")
    haltestellen = oepnv._parse(dateien[-1])
    assert haltestellen.haltestellenbereich.is_unique
    assert haltestellen.crs == settings.CRS
    assert 800 <= len(haltestellen) < int(haltestellen.steig_anz.sum())
    assert haltestellen.geometry.x.min() > 200_000
    assert haltestellen.geometry.y.min() > 5_000_000
