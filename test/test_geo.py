"""Tests für scrapers/geo.py (K-03): Stadtteilgrenzen."""
from config import settings
from scrapers.geo import lade_schluessel, load_stadtteile


def test_load_stadtteile_86_flaechen_in_epsg_25832():
    gdf = load_stadtteile()
    assert len(gdf) == settings.ANZAHL_STADTTEILE
    assert gdf.crs.to_string() == settings.CRS
    assert gdf.stadtteil_id.map(type).eq(str).all()
    assert gdf.stadtteil_id.is_unique
    assert set(gdf.stadtteil_id) == set(lade_schluessel().stadtteil_id)
    assert gdf.geometry.is_valid.all()


def test_load_stadtteile_gesamtflaeche_rund_405_km2():
    assert 400 < load_stadtteile().flaeche_km2.sum() < 410
