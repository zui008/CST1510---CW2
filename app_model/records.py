"""SQL for the data: load, search, add, update, delete."""
from datetime import datetime

import pandas as pd


def load_csv(conn, path):
    """Replace the records table with the CSV. Returns the number of rows."""
    df = pd.read_csv(path)
    df.to_sql("records", conn, if_exists="replace", index=False)
    conn.commit()
    return len(df)


def get_columns(conn):
    return [row[1] for row in conn.execute("PRAGMA table_info(records)")]


def _check_column(conn, column):
    """Column names cannot be ? placeholders, so only allow real ones."""
    if column not in get_columns(conn):
        raise ValueError(f"Unknown column: {column}")


def has_records(conn):
    return bool(get_columns(conn)) and count_records(conn) > 0


def count_records(conn):
    return conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]


def get_all_records(conn):
    return pd.read_sql_query("SELECT rowid AS row_id, * FROM records", conn)


def search_records(conn, column, text):
    if column != "row_id":
        _check_column(conn, column)
    name = "rowid" if column == "row_id" else f'"{column}"'
    # % and _ are wildcards in LIKE, so escape them to search for the characters themselves
    safe = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return pd.read_sql_query(
        f"SELECT rowid AS row_id, * FROM records WHERE {name} LIKE ? ESCAPE '\\'",
        conn, params=(f"%{safe}%",))


def check_value(column, value):
    """Input check for one value. Returns an error message, or None if fine."""
    if column == "place" and not str(value).strip():
        return "Place cannot be empty."
    if column == "magnitude" and not 0 <= value <= 10:
        return "Magnitude must be between 0 and 10."
    if column == "tsunami" and value not in (0, 1):
        return "Tsunami must be 0 or 1."
    if column == "date":
        try:
            datetime.strptime(str(value), "%Y-%m-%d")
        except ValueError:
            return "Date must look like 2026-12-23."
    return None


def check_values(values):
    """Input check for a new row. Returns the first error message, or None if fine."""
    for column in ("place", "magnitude"):          # these two must always be there
        if column not in values:
            return f"{column.capitalize()} is missing."
    for column, value in values.items():
        problem = check_value(column, value)
        if problem:
            return problem
    return None


def add_record(conn, values):
    for column in values:
        _check_column(conn, column)
    names = ", ".join(f'"{c}"' for c in values)
    marks = ", ".join("?" for _ in values)
    conn.execute(f"INSERT INTO records ({names}) VALUES ({marks})", list(values.values()))
    conn.commit()


def update_record(conn, row_id, column, value):
    """Change one value. Returns the number of rows changed (0 or 1)."""
    _check_column(conn, column)
    cursor = conn.execute(f'UPDATE records SET "{column}" = ? WHERE rowid = ?', (value, row_id))
    conn.commit()
    return cursor.rowcount


def delete_record(conn, row_id):
    cursor = conn.execute("DELETE FROM records WHERE rowid = ?", (row_id,))
    conn.commit()
    return cursor.rowcount
