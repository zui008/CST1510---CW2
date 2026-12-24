"""Tests for app_model/records.py: load, search, add, update, delete, and the SQL-injection defences."""

import pandas as pd
import pytest

from app_model.records import (add_record, check_value, check_values, count_records, delete_record, get_all_records,
                               get_columns, has_records, load_csv, search_records, update_record)
from app_model.setup import ensure_database


def test_load_csv_loads_every_row(conn, sample_csv):
    assert load_csv(conn, sample_csv) == 4
    assert count_records(conn) == 4
    assert get_columns(conn) == ["place", "region", "significance", "depth_km"]


def test_search_finds_matches_and_returns_nothing_when_no_match(conn_with_records):
    assert list(search_records(conn_with_records, "place", "bord")["place"]) == ["Borduria"]
    assert search_records(conn_with_records, "place", "zzz").empty


def test_injection_in_the_search_VALUE_is_treated_as_plain_text(conn_with_records):
    result = search_records(conn_with_records, "place", "x' OR '1'='1")
    assert result.empty                       # with an f-string this would have returned every row


def test_injection_in_the_COLUMN_NAME_is_refused(conn_with_records):
    with pytest.raises(ValueError):
        search_records(conn_with_records, "place; DROP TABLE users", "x")
    with pytest.raises(ValueError):
        update_record(conn_with_records, 1, "nope", 5)


def test_add_record_adds_exactly_one_row(conn_with_records):
    add_record(conn_with_records, {"place": "Elbonia", "significance": 5})
    assert count_records(conn_with_records) == 5


def test_update_changes_only_the_chosen_row(conn_with_records):
    assert update_record(conn_with_records, 2, "significance", 999) == 1
    df = get_all_records(conn_with_records).set_index("row_id")
    assert df.loc[2, "significance"] == 999
    assert df.loc[1, "significance"] == 100          # the WHERE stopped the other rows changing


def test_update_and_delete_of_a_missing_row_change_nothing(conn_with_records):
    assert update_record(conn_with_records, 9999, "significance", 1) == 0
    assert delete_record(conn_with_records, 9999) == 0
    assert count_records(conn_with_records) == 4


def test_delete_removes_only_one_row(conn_with_records):
    assert delete_record(conn_with_records, 1) == 1
    assert count_records(conn_with_records) == 3


def test_ensure_database_loads_csv_on_a_fresh_start_and_only_once(conn, sample_csv):
    assert has_records(conn) is False
    assert ensure_database(conn, sample_csv) is True
    add_record(conn, {"place": "Extra"})
    assert ensure_database(conn, sample_csv) is False     # second call must NOT wipe the added row
    assert count_records(conn) == 5


def test_ensure_database_without_a_csv_does_not_crash(conn, tmp_path):
    assert ensure_database(conn, tmp_path / "missing.csv") is False


def test_check_values_refuses_empty_place_and_impossible_magnitude():
    assert check_values({"place": "  ", "magnitude": 5}) is not None
    assert check_values({"place": "Aland", "magnitude": 11}) is not None
    assert check_values({"place": "Aland", "magnitude": -1}) is not None
    assert check_values({"place": "Aland", "magnitude": 5}) is None


def test_percent_and_underscore_are_searched_as_ordinary_characters(conn_with_records):
    assert search_records(conn_with_records, "place", "%").empty
    assert search_records(conn_with_records, "place", "_").empty
    add_record(conn_with_records, {"place": "100% Ridge"})
    assert list(search_records(conn_with_records, "place", "%")["place"]) == ["100% Ridge"]


def test_check_value_refuses_a_bad_date_and_tsunami_flag():
    assert check_value("date", "banana") is not None
    assert check_value("date", "2026-13-01") is not None
    assert check_value("date", "2026-12-23") is None
    assert check_value("tsunami", 7) is not None
    assert check_value("tsunami", 1.0) is None
