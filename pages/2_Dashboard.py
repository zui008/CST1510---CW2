"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

My question about the data: which categories have the highest average value, and how
spread out are the rows inside the category I choose?
"""

import pandas as pd
import streamlit as st

from app_model.analysis import DataSet
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
try:
    data = DataSet(get_all_records(conn))
except Exception:          # the records table does not exist yet
    data = DataSet(pd.DataFrame())
conn.close()

if data.is_empty():
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
category = st.sidebar.selectbox("Group by (text column)", data.text_columns)
value = st.sidebar.selectbox("Measure (number column)", data.number_columns)

# filter
choices = sorted(data.df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
data = data.filter_by(category, chosen).drop_missing(value)

if data.is_empty():
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
numbers = data.summary(value)
c1, c2, c3 = st.columns(3)
c1.metric("Rows", numbers["rows"])
c2.metric(f"Average {value}", numbers["average"])
c3.metric(f"Highest {value}", numbers["highest"])

# earthquake facts, using Earthquake objects
strongest = data.strongest()
if strongest:
    st.info(f"Strongest in this selection: {strongest.describe()}")

quakes = data.earthquakes()
left, right = st.columns(2)
left.subheader("Magnitude classes")
left.bar_chart(pd.Series([q.magnitude_class() for q in quakes]).value_counts())
right.subheader("Depth bands")
right.bar_chart(pd.Series([q.depth_band() for q in quakes]).value_counts())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(data.count_by(category))
right.subheader(f"Average {value} per {category}")
right.bar_chart(data.average_by(category, value))

st.subheader(f"Top 5 {category} by average {value}")
st.bar_chart(data.top(category, value, 5))

st.subheader(f"Every row: {value}")
st.line_chart(data.df[value].reset_index(drop=True))
