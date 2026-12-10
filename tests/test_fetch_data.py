"""Tests for fetch_data.py (Week 8): cleaning the API reply, with no internet needed."""
from unittest.mock import MagicMock, patch

import pytest
import requests

import fetch_data

REPLY = [
    {"country": "Italy", "continent": "Europe", "cases": 10, "deaths": 1, "recovered": 0,
     "tests": 5, "population": 100, "active": 0, "countryInfo": {"iso2": "IT"}},
    {"country": "Cruise Ship", "continent": "", "cases": 9, "deaths": 2, "recovered": 7,
     "tests": None, "population": None, "active": 0, "countryInfo": {}},          # blank continent
    {"country": "NoCases", "continent": "Asia", "cases": None, "deaths": 1, "recovered": 0,
     "tests": 1, "population": 5, "active": 0, "countryInfo": {}},                 # missing cases
]


def test_make_table_flattens_nested_fields():
    table = fetch_data.make_table(REPLY, None)
    assert "countryInfo_iso2" in table.columns        # a dict inside a dict became one column


def test_tidy_data_drops_rows_missing_cases_or_continent():
    tidy = fetch_data.tidy_data(fetch_data.make_table(REPLY, None))
    assert list(tidy["country"]) == ["Italy"]
    assert list(tidy.columns) == fetch_data.KEEP


def test_get_data_returns_the_json_and_sets_a_timeout():
    fake = MagicMock()
    fake.json.return_value = REPLY
    with patch("fetch_data.requests.get", return_value=fake) as mock_get:
        assert fetch_data.get_data("http://example.test", {}) == REPLY
    assert mock_get.call_args.kwargs["timeout"] == 15


@pytest.mark.parametrize("problem", [requests.ConnectionError("down"), requests.Timeout("slow")])
def test_get_data_returns_none_instead_of_crashing(problem):
    with patch("fetch_data.requests.get", side_effect=problem):
        assert fetch_data.get_data("http://example.test", {}) is None
