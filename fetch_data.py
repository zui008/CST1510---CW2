"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Data set: earthquakes of magnitude 4.5+ in the past 30 days (USGS), no API key needed.
Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests

# ---- Settings: the only part you change for your own data ----------------

URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_month.geojson"
PARAMS = {}
RECORDS_KEY = "features"          # the earthquakes are a list under this key

RENAME = {"properties_mag": "magnitude", "properties_sig": "significance",
          "properties_tsunami": "tsunami", "properties_place": "place"}
KEEP = ["region", "place", "date", "magnitude", "depth_km", "significance", "tsunami"]
MUST_HAVE = ["region", "place", "magnitude"]    # drop any row that is empty in these columns

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

# ---- The functions ----------------------------------------------------------


def get_data(url, params):
    """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    except (requests.RequestException, ValueError) as error:   # ValueError: the reply was not valid JSON
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


def add_columns(df):
    """Make the columns the API does not give directly."""
    df = df.copy()
    df["region"] = df["properties_place"].str.split(",").str[-1].str.strip()   # text after the last comma
    df["depth_km"] = df["geometry_coordinates"].str[2]      # [longitude, latitude, depth]
    df["date"] = pd.to_datetime(df["properties_time"], unit="ms").dt.strftime("%Y-%m-%d")
    return df


def tidy_data(df, rename=RENAME, keep=KEEP, must_have=MUST_HAVE):
    """Rename, keep and clean the columns.

    The settings are parameters (with the project settings as defaults) so a test can
    pass its own small settings without touching the real ones.
    """
    df = df.rename(columns=rename)
    df = df[keep]
    df = df.replace("", pd.NA)      # treat "" as missing too
    df = df.dropna(subset=must_have)
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        if table.empty:       # keep the old raw.csv rather than crash or overwrite it
            raise SystemExit("The feed returned no earthquakes, so nothing was saved.")
        table = tidy_data(add_columns(table))
        print(table.head())
        save_data(table, RAW_FILE)
        print("\nAverage magnitude by region (regions with 5+ earthquakes), for the report:")
        stats = table.groupby("region")["magnitude"].agg(["count", "mean"])
        print(stats[stats["count"] >= 5].sort_values("mean", ascending=False).round(2).head(8))
