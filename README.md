# Earthquake Explorer

CST1510 Coursework 2. A Python and Streamlit web application which allows users to investigate information relating to recent global earthquakes. Users can register and then search, visualise and modify information.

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

Data available
No files must be downloaded. Enter the URL (typically http://localhost:8501) into your browser and create and then sign-in to a new account. Passwords must be at least 8 characters long. On initial running a database will also be set-up.

## Data
A file called DATA/raw.csv contains 491 earthquakes of 4.5+ magnitude and includes information for the 30 days up to when it was downloaded on 25th December 2026. Data is sourced from the USGS GeoJSON API and no API key is required.(https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php)

| Column | Meaning |
|---|---|
| `region` | Text after the last comma in the place name |
| `place` | Description of the location |
| `date` | Date of the earthquake (UTC) |
| `magnitude` | Strength of the earthquake |
| `depth_km` | Depth in kilometres |
| `significance` | USGS score for how significant the event was |
| `tsunami` | USGS tsunami flag (1 or 0); 1 does not confirm that a tsunami happened |

To download updated information use ‘python fetch_data.py’. To clear an apps data close the app and remove the file DATA/app.db. Reopen the app and all users and changes will also be removed.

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

I used Generative AI (such as Gemini) to overcome issues where double data has been shown to me following deployment. I also used it to both resolve and identify a number of issues.
