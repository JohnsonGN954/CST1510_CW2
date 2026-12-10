"""Tests for app_model/setup.py: a fresh clone or deployment must build its own database."""
from app_model.records import add_record, count_records
from app_model.setup import ensure_ready, table_exists


def test_fresh_database_gets_its_tables_and_data(conn, csv_file):
    assert not table_exists(conn, "records")
    assert ensure_ready(conn, csv_file) == "loaded"
    assert table_exists(conn, "users") and count_records(conn) == 4


def test_second_call_does_not_reload_or_wipe_edits(conn, csv_file):
    ensure_ready(conn, csv_file)
    add_record(conn, {"country": "Testland"})
    assert ensure_ready(conn, csv_file) == "ready"
    assert count_records(conn) == 5


def test_missing_csv_is_reported_not_a_crash(conn, tmp_path):
    assert ensure_ready(conn, tmp_path / "nope.csv") == "no data"
