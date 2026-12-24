"""Tests that a logged-out visitor is blocked from every protected page (uses Streamlit's own test runner)."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from app_model.db import connect_database

ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize("page", ["1_Data.py", "2_Dashboard.py", "3_Manage.py"])
def test_logged_out_user_is_blocked_on_every_page(page):
    app = AppTest.from_file(str(ROOT / "pages" / page)).run()
    assert not app.exception
    assert any("log in first" in w.value.lower() for w in app.warning)
    assert len(app.dataframe) == 0 and len(app.metric) == 0       # nothing from the page body was drawn


def test_home_page_shows_login_and_register_when_logged_out(tmp_path, monkeypatch):
    monkeypatch.setattr("app_model.db.DB_PATH", tmp_path / "home.db")   # never touch the real database
    monkeypatch.setattr("app_model.setup.RAW_FILE", tmp_path / "none.csv")
    app = AppTest.from_file(str(ROOT / "main.py")).run()
    assert not app.exception
    assert [t.label for t in app.tabs] == ["Log in", "Register"]


def test_logged_in_user_sees_the_dashboard(tmp_path, monkeypatch):
    monkeypatch.setattr("app_model.db.DB_PATH", tmp_path / "dash.db")
    conn = connect_database()
    pd.DataFrame({"region": ["Japan"], "place": ["near Japan"], "date": ["2026-12-01"], "magnitude": [6.1],
                  "depth_km": [35.0], "significance": [500], "tsunami": [0]}
                 ).to_sql("records", conn, index=False)
    conn.close()
    app = AppTest.from_file(str(ROOT / "pages" / "2_Dashboard.py"))
    app.session_state["logged_in"] = True
    app.run()
    assert not app.exception
    assert len(app.metric) == 3
    assert "Strong" in app.info[0].value
