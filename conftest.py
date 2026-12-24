"""
conftest.py - shared test set-up. Pytest runs this first.

Every test gets its own temporary database, so the tests never touch DATA/app.db.
(This file also sits in the project root, which makes pytest add that folder to the import
path, so  from app_model... import ...  works inside the tests.)
"""

import pandas as pd
import pytest

from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import create_user_table


@pytest.fixture
def conn(tmp_path):
    """An empty database with the users table."""
    connection = connect_database(tmp_path / "test.db")
    create_user_table(connection)
    yield connection
    connection.close()


@pytest.fixture
def sample_csv(tmp_path):
    """A small, known CSV so the tests know exactly what to expect."""
    df = pd.DataFrame({
        "place":   ["Aland", "Borduria", "Carpania", "Dalmatia"],
        "region": ["Europe", "Europe", "Asia", "Asia"],
        "significance":     [100, 300, 200, None],
        "depth_km": [10, 30, 20, 40],
    })
    path = tmp_path / "raw.csv"
    df.to_csv(path, index=False)
    return path


@pytest.fixture
def conn_with_records(conn, sample_csv):
    """The database from `conn`, with the sample records loaded."""
    load_csv(conn, sample_csv)
    return conn
