"""Tests for app_model/records.py: loading the CSV and the add / search / update / delete functions."""
import pytest

from app_model.records import (add_record, count_records, delete_record, get_all_records,
                               get_columns, load_csv, search_records, update_record)


@pytest.fixture
def loaded(conn, csv_file):
    load_csv(conn, csv_file)
    return conn


def test_load_csv_copies_every_row(conn, csv_file):
    assert load_csv(conn, csv_file) == 4
    assert count_records(conn) == 4
    assert get_columns(conn) == ["country", "continent", "cases", "deaths", "population"]


def test_loading_twice_does_not_duplicate_rows(loaded, csv_file):
    load_csv(loaded, csv_file)
    assert count_records(loaded) == 4                # if_exists="replace"


def test_reloading_wipes_edits_made_in_the_table(loaded, csv_file):
    add_record(loaded, {"country": "Testland"})
    assert count_records(loaded) == 5
    load_csv(loaded, csv_file)                       # documented behaviour of "replace"
    assert count_records(loaded) == 4


def test_get_all_records_has_a_row_id_column(loaded):
    df = get_all_records(loaded)
    assert list(df.columns)[0] == "row_id" and len(df) == 4


def test_search_finds_part_of_a_word(loaded):
    result = search_records(loaded, "country", "ital")
    assert list(result["country"]) == ["Italy"]
    assert search_records(loaded, "country", "zzz").empty


def test_search_refuses_a_column_name_that_does_not_exist(loaded):
    with pytest.raises(ValueError):
        search_records(loaded, "country; DROP TABLE records", "x")
    assert count_records(loaded) == 4                # nothing was dropped


def test_add_update_delete_one_row(loaded):
    add_record(loaded, {"country": "Testland", "continent": "Europe", "cases": 10})
    row_id = int(get_all_records(loaded).iloc[-1]["row_id"])

    assert update_record(loaded, row_id, "cases", 99) == 1
    assert get_all_records(loaded).iloc[-1]["cases"] == 99

    assert delete_record(loaded, row_id) == 1
    assert count_records(loaded) == 4


def test_update_and_delete_of_a_missing_row_change_nothing(loaded):
    assert update_record(loaded, 99999, "cases", 1) == 0
    assert delete_record(loaded, 99999) == 0
    assert count_records(loaded) == 4


def test_update_only_changes_the_chosen_row(loaded):
    before = get_all_records(loaded)
    update_record(loaded, 2, "cases", 777)
    after = get_all_records(loaded)
    assert after.loc[after["row_id"] == 2, "cases"].iloc[0] == 777
    assert after[after["row_id"] != 2].equals(before[before["row_id"] != 2])   # the WHERE protected the others
