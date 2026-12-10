"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

Question this page answers: which continent has the most COVID-19 deaths, and how do
the continents compare on fatality rate (deaths as a percentage of cases)?
[Edit this question so it is yours.]
"""

import streamlit as st

from app_model.db import connect_database
from app_model.setup import ensure_ready
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.summary import HealthSummary

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
ensure_ready(conn)
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# ---- Health summary: uses my HealthSummary class (app_model/summary.py) ----
summary = HealthSummary(df)
continent = st.selectbox("Continent", ["All"] + summary.continents())
selected = summary.for_continent(continent)

totals = selected.totals()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Countries", totals["countries"])
m2.metric("Cases", f"{totals['cases']:,}")
m3.metric("Deaths", f"{totals['deaths']:,}")
m4.metric("Fatality rate", f"{totals['fatality_rate']}%")

left, right = st.columns(2)
left.subheader("Deaths by continent")
left.bar_chart(summary.by_continent()["deaths"])
right.subheader("Top 10 countries by deaths")
right.bar_chart(selected.top_countries("deaths", 10).set_index("country"))

st.divider()
st.subheader("Explore any column")

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))
