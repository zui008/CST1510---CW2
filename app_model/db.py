"""Connect to the SQLite database."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=None):
    """Open the database (the file is created if it does not exist)."""
    path = Path(path or DB_PATH)
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)
