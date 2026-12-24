# Earthquake Explorer

CST1510 Coursework 2. A web app, built with Python and Streamlit, for exploring recent earthquakes around the world. Create an account, log in, then search, chart and edit the data.

## What you can do

| Page | Features |
|---|---|
| Home | Register, log in, log out |
| Data | Search any column, filter by a number range, sort |
| Dashboard | Headline figures, strongest earthquake, magnitude and depth charts, grouped and filtered from the sidebar |
| Manage | Add, edit and delete rows |

The Data, Dashboard and Manage pages require a login.

## Quick start

You need Python 3.10 or newer.

```bash
git clone https://github.com/zui008/CST1510---CW2.git
cd CST1510---CW2
python3 -m venv .venv      # Windows: python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\Scripts\activate
# Mac or Linux
source .venv/bin/activate
```

Install and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

A copy of the data is included, so there is nothing to download first. Open the address shown in the terminal (usually http://localhost:8501), register an account and log in. Passwords need at least 8 characters. The database is created automatically on the first start.

## Data

The included `DATA/raw.csv` holds 491 earthquakes of magnitude 4.5 and above, covering the 30 days before it was downloaded on 25 December 2026. It comes from the [USGS GeoJSON feed](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php), and no API key is needed.

| Column | Meaning |
|---|---|
| `region` | Text after the last comma in the place name |
| `place` | Description of the location |
| `date` | Date of the earthquake (UTC) |
| `magnitude` | Strength of the earthquake |
| `depth_km` | Depth in kilometres |
| `significance` | USGS score for how significant the event was |
| `tsunami` | USGS tsunami flag (1 or 0); 1 does not confirm that a tsunami happened |

To download newer data, run `python fetch_data.py`. The app keeps its existing records, so stop it, delete `DATA/app.db` and start it again. This also deletes all accounts and edits.

## Project structure

```
main.py            home page: register and log in
pages/             Data, Dashboard and Manage pages
app_model/         database, users, records, analysis and login code
fetch_data.py      downloads the data to DATA/raw.csv
load_data.py       fills the database from the command line (optional)
tests/             automated tests
conftest.py        shared test setup
DATA/              raw.csv, plus app.db once created
requirements.txt   packages to install
Week 08 to 11/     weekly coursework the app grew from
```

## Tests

```bash
python -m pytest -q
```

There are 43 tests. They use temporary databases and a fake API, so they need no internet and leave your data alone.

## Security

- Passwords are salted and hashed with bcrypt. The plain password is never stored.
- SQL values are passed with `?` placeholders, and column names are checked against the table.
- `DATA/app.db`, `.env` and `.streamlit/secrets.toml` are excluded from Git.

## Known limitations

- Any logged-in user can edit or delete records.
- There is no limit on failed login attempts.

## Use of generative AI

Generative AI (Claude) was used extensively: it wrote code and tests, found and fixed bugs, and drafted the documentation. The module teacher confirmed that this level of use is permitted.
