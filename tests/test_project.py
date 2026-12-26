"""Sanity checks on the data behind the charts.  Run: python -m pytest"""
import pytest

from src.data import FIRST_YEAR, LAST_YEAR, countries, load_data
from src.insights import decoupling_table, fuel_mix, series

df = load_data()


def test_years_and_uniqueness():
    assert (df.year.min(), df.year.max()) == (FIRST_YEAR, LAST_YEAR)
    assert not df.duplicated(["country", "year"]).any()


def test_only_real_countries_are_ranked():
    assert "World" not in set(countries(df).country)


def test_fuel_sources_add_up_to_total():
    total = series(df, "World")["co2"]
    assert fuel_mix(df, "World").sum(axis=1).values == pytest.approx(total.values, rel=0.01)


def test_decoupled_means_gdp_up_and_co2_down():
    chosen = decoupling_table(df).query("decoupled")
    assert (chosen.gdp_change > 0).all() and (chosen.co2_change < 0).all()
