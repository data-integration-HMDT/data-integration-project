"""Inhaltliche Tests für scrapers/demografie.py (S-05)."""
import pytest

from config import settings
from scrapers import demografie


@pytest.fixture(scope="module")
def roh():
    return demografie._parse(demografie._download(neu_laden=False))


def test_parse_nur_stadtteile_ein_jahr(roh):
    assert len(roh) == settings.ANZAHL_STADTTEILE
    assert roh.stadtteil_id.is_unique
    assert roh.stadtteil_id.str.fullmatch(r"[1-9]\d{2}").all()


def test_parse_zahlen_sind_numerisch(roh):
    assert roh[list(demografie.KATALOG_SPALTEN)].dtypes.map(lambda t: t.kind in "fi").all()


def test_wertebereiche():
    df = demografie.run()
    assert df.notna().all().all()
    assert (df.einwohner_anz > 0).all()
    assert 1_000_000 < df.einwohner_anz.sum() < 1_300_000
    for spalte in ("alter_18_29_pct", "einpersonen_hh_pct"):
        assert df[spalte].between(0, 100).all()
    assert df.haushalt_groesse_mittel.between(1, 4).all()
