"""Tests for app_model/summary.py: the HealthSummary class."""
import pandas as pd
import pytest

from app_model.summary import HealthSummary
from conftest import SAMPLE_ROWS


@pytest.fixture
def summary():
    return HealthSummary(pd.DataFrame(SAMPLE_ROWS))


def test_missing_columns_are_refused():
    with pytest.raises(ValueError):
        HealthSummary(pd.DataFrame({"country": ["Italy"]}))


def test_incomplete_rows_are_dropped_on_creation():
    rows = SAMPLE_ROWS + [{"country": "Ghost", "continent": None, "cases": 5, "deaths": 1, "population": 1}]
    assert len(HealthSummary(pd.DataFrame(rows)).records) == 4


def test_fatality_rate_and_zero_cases():
    assert HealthSummary.fatality_rate(1000, 50) == 5.0
    assert HealthSummary.fatality_rate(0, 0) == 0.0          # no division by zero


def test_totals(summary):
    assert summary.totals() == {"countries": 4, "cases": 9800, "deaths": 560, "fatality_rate": 5.71}


def test_for_continent_returns_a_new_object_and_leaves_the_original_alone(summary):
    europe = summary.for_continent("Europe")
    assert europe is not summary
    assert europe.totals()["countries"] == 1 and summary.totals()["countries"] == 4
    assert summary.for_continent("All") is summary


def test_by_continent_table(summary):
    table = summary.by_continent()
    assert list(table.index) == ["Africa", "Asia", "Europe", "South America"]
    assert table.loc["South America", "fatality_rate"] == 8.0
    assert table.loc["Africa", "deaths"] == 20


def test_top_countries_are_ordered_and_the_measure_is_checked(summary):
    assert list(summary.top_countries("deaths", 2)["country"]) == ["Brazil", "Japan"]
    assert list(summary.top_countries("cases", 1)["country"]) == ["Brazil"]
    with pytest.raises(ValueError):
        summary.top_countries("population")
