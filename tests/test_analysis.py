"""Tests for the DataSet class (the numbers behind the dashboard)."""

import pandas as pd

from app_model.analysis import DataSet
from app_model.records import get_all_records


def make_dataset(conn_with_records):
    return DataSet(get_all_records(conn_with_records))


def test_column_types_are_split_and_row_id_is_not_counted_as_data(conn_with_records):
    data = make_dataset(conn_with_records)
    assert "row_id" not in data.number_columns
    assert data.number_columns == ["significance", "depth_km"]
    assert data.text_columns == ["place", "region"]


def test_summary_ignores_missing_values(conn_with_records):
    summary = make_dataset(conn_with_records).summary("significance")     # significance: 100, 300, 200, None
    assert summary == {"rows": 4, "average": 200.0, "highest": 300.0}


def test_filter_by_returns_a_new_dataset_and_leaves_the_original_alone(conn_with_records):
    data = make_dataset(conn_with_records)
    europe = data.filter_by("region", ["Europe"])
    assert len(europe.df) == 2 and len(data.df) == 4


def test_filter_to_nothing_gives_an_empty_dataset(conn_with_records):
    assert make_dataset(conn_with_records).filter_by("region", ["Mars"]).is_empty()


def test_average_by_and_top(conn_with_records):
    data = make_dataset(conn_with_records).drop_missing("significance")
    assert data.average_by("region", "significance")["Europe"] == 200.0
    assert list(data.top("region", "depth_km", 1).index) == ["Asia"]   # Asia 30 beats Europe 20
    assert data.count_by("region")["Europe"] == 2
