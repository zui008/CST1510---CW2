"""Tests for the Earthquake class and the DataSet methods that use it."""

import pandas as pd

from app_model.analysis import DataSet
from app_model.models import Earthquake


def test_magnitude_class_changes_exactly_at_each_boundary():
    classes = [Earthquake("x", m, 10).magnitude_class() for m in (4.9, 5.0, 6.0, 7.0, 8.0)]
    assert classes == ["Light or smaller", "Moderate", "Strong", "Major", "Great"]


def test_depth_band_boundaries_and_missing_depth():
    bands = [Earthquake("x", 5, d).depth_band() for d in (69.9, 70, 299.9, 300, None)]
    assert bands == ["Shallow", "Intermediate", "Intermediate", "Deep", "Unknown"]


def test_strongest_picks_the_highest_magnitude_and_skips_missing():
    data = DataSet(pd.DataFrame({"place": ["a", "b", "c"], "magnitude": [5.1, None, 6.4],
                                 "depth_km": [10, 20, 400]}))
    assert data.strongest().describe() == "M6.4 (Strong), deep depth, c"


def test_strongest_of_no_rows_is_none():
    assert DataSet(pd.DataFrame({"place": [], "magnitude": [], "depth_km": []})).strongest() is None
