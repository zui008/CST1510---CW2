"""Tests for fetch_data.py. The internet is replaced by a mock, so these tests are fast and never fail because of the network."""

from unittest.mock import MagicMock, patch

import pandas as pd
import requests

import fetch_data


def test_get_data_returns_json_when_api_works():
    fake = MagicMock()
    fake.json.return_value = [{"place": "Aland"}]
    with patch("fetch_data.requests.get", return_value=fake):
        assert fetch_data.get_data("http://x", {}) == [{"place": "Aland"}]


def test_get_data_returns_none_when_internet_is_down(capsys):
    with patch("fetch_data.requests.get", side_effect=requests.ConnectionError("no internet")):
        assert fetch_data.get_data("http://x", {}) is None       # no crash
    assert "Could not get the data" in capsys.readouterr().out


def test_get_data_returns_none_on_http_error():
    fake = MagicMock()
    fake.raise_for_status.side_effect = requests.HTTPError("404")
    with patch("fetch_data.requests.get", return_value=fake):
        assert fetch_data.get_data("http://x", {}) is None


def test_make_table_flattens_nested_records_under_a_key():
    data = {"features": [{"properties": {"mag": 5}}, {"properties": {"mag": 6}}]}
    table = fetch_data.make_table(data, "features")
    assert list(table["properties_mag"]) == [5, 6]


def test_tidy_data_keeps_columns_and_drops_rows_missing_a_must_have():
    raw = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", "z"], "junk": [0, 0, 0]})
    tidy = fetch_data.tidy_data(raw, rename={"a": "alpha"}, keep=["alpha", "b"], must_have=["alpha"])
    assert list(tidy.columns) == ["alpha", "b"]          # renamed, junk column gone
    assert len(tidy) == 2                                # the row with no alpha is dropped


def test_tidy_data_treats_an_empty_string_as_missing():
    raw = pd.DataFrame({"name": ["a", "ship"], "region": ["Asia", ""]})
    tidy = fetch_data.tidy_data(raw, rename={}, keep=["name", "region"], must_have=["region"])
    assert list(tidy["name"]) == ["a"]


def test_add_columns_makes_region_depth_and_date():
    raw = pd.DataFrame({"properties_place": ["10 km S of Town, Japan"],
                        "geometry_coordinates": [[140.0, 35.0, 12.5]],
                        "properties_time": [0]})
    row = fetch_data.add_columns(raw).iloc[0]
    assert (row["region"], row["depth_km"], row["date"]) == ("Japan", 12.5, "1970-01-01")
