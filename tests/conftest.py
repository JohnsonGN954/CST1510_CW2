"""Shared test set-up: a fresh temporary database and a small CSV for every test.

Nothing here touches the real DATA/app.db or the internet.
"""
import pandas as pd
import pytest

from app_model.db import connect_database
from app_model.schema import create_user_table

SAMPLE_ROWS = [
    {"country": "Italy", "continent": "Europe", "cases": 1000, "deaths": 50, "population": 60000000},
    {"country": "Japan", "continent": "Asia", "cases": 3000, "deaths": 90, "population": 125000000},
    {"country": "Brazil", "continent": "South America", "cases": 5000, "deaths": 400, "population": 215000000},
    {"country": "Kenya", "continent": "Africa", "cases": 800, "deaths": 20, "population": 54000000},
]


@pytest.fixture
def csv_file(tmp_path):
    """A tiny raw.csv with the same kind of columns as the real Health data."""
    path = tmp_path / "raw.csv"
    pd.DataFrame(SAMPLE_ROWS).to_csv(path, index=False)
    return path


@pytest.fixture
def conn(tmp_path):
    """A brand-new empty database with the users table, closed after the test."""
    connection = connect_database(tmp_path / "test.db")
    create_user_table(connection)
    yield connection
    connection.close()


class FakeClient:
    """Pretends to be the AI client. It remembers what it was sent, and can be told to fail."""

    def __init__(self, error=None):
        self.sent = None
        self.options = None
        self.error = error
        self.chat = self                 # so client.chat.completions.create(...) works
        self.completions = self

    def create(self, **kwargs):
        if self.error:
            raise self.error
        self.sent = kwargs["messages"]
        self.options = kwargs
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()
