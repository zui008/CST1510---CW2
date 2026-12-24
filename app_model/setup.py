"""Prepare the database on a fresh start."""
from pathlib import Path

from app_model.records import has_records, load_csv
from app_model.schema import create_user_table

RAW_FILE = Path(__file__).parent.parent / "DATA" / "raw.csv"


def ensure_database(conn, csv_path=None):
    """Create the users table; load the CSV only if there are no records.
    Returns True if it loaded the data."""
    create_user_table(conn)
    path = Path(csv_path or RAW_FILE)
    if has_records(conn) or not path.exists():
        return False
    load_csv(conn, path)
    return True
