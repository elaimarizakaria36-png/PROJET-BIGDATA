#!/usr/bin/env python3
"""Job Search Page - Search and filter job offers"""

import os
from datetime import datetime
import warnings

import pandas as pd
import streamlit as st

from data_loader import load_jobs

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Job Search", page_icon="🔍", layout="wide")

CSS = """
<style>
.stApp {background: linear-gradient(180deg, #111827 0%, #0b1220 100%);}
.stButton > button {background: linear-gradient(135deg, #00BFFF 0%, #7B61FF 100%); color: white; border-radius: 12px; border: none;}
.stTextInput input, .stSelectbox select, .stMultiselect input {background: #111827; color: #e5e7eb; border: 1px solid #374151; border-radius: 10px;}
.stDataFrame div.stDataFrame {background: #0F172A;}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

DB_CONFIG = {
    "server": os.getenv("SQL_SERVER", "DESKTOP-GSG7AD1\\SQLEXPRESS"),
    "database": os.getenv("SQL_DATABASE", "JobMarketDW"),
    "driver": "{ODBC Driver 17 for SQL Server}",
    "trusted_connection": True,
}


def load_all_jobs():
    return load_jobs(DB_CONFIG)


def extract_skills(skills_str):
    if not skills_str or skills_str == "[]":
        return []
    skills_text = str(skills_str).replace("[", "").replace("]", "").replace('"', "").replace("'", "")
    return [skill.strip() for skill in skills_text.split(",") if skill.strip()]


st.markdown(
    """
    # 🔍 Job Search
    Explore job offers with advanced filters, salary and skills insights.
    """
)

with st.spinner("Loading jobs..."):
    df = load_all_jobs()

if df.empty:
    st.error("No job data available. Please run the pipeline and refresh.")
    st.stop()

left, center, right = st.columns([3, 2, 2])

with left:
    search_title = st.text_input("Job Title", placeholder="Data Engineer, Python Developer, Data Scientist")
    search_skills = st.text_input("Skills", placeholder="Python, SQL, AWS")

with center:
    search_company = st.text_input("Company", placeholder="Google, Microsoft, IBM")
    selected_contract = st.selectbox(
        "Contract Type", ["All"] + sorted(df["contract_type"].dropna().unique().tolist())
    )

with right:
    search_location = st.text_input("Location", placeholder="Paris, Remote, Casablanca")
    selected_source = st.selectbox("Source", ["All"] + sorted(df["source"].dropna().unique().tolist()))

filtered = df.copy()

if search_title:
    filtered = filtered[filtered["title"].fillna("").str.contains(search_title, case=False, na=False)]
if search_company:
    filtered = filtered[filtered["company"].fillna("").str.contains(search_company, case=False, na=False)]
if search_location:
    filtered = filtered[filtered["location"].fillna("").str.contains(search_location, case=False, na=False)]
if search_skills:
    filtered = filtered[filtered["skills"].fillna("").astype(str).str.contains(search_skills, case=False, na=False)]

if selected_contract != "All":
    filtered = filtered[filtered["contract_type"] == selected_contract]
if selected_source != "All":
    filtered = filtered[filtered["source"] == selected_source]

st.markdown("---")
count_col1, count_col2, count_col3, count_col4 = st.columns(4)
count_col1.metric("Jobs Found", len(filtered))
count_col2.metric("Companies", filtered["company"].nunique())
count_col3.metric("Locations", filtered["location"].nunique())
count_col4.metric("Sources", filtered["source"].nunique())

st.markdown("---")

if len(filtered) == 0:
    st.warning("No jobs match your search criteria. Try a different combination.")
else:
    st.subheader("💼 Job Listings")

    for _, row in filtered.iterrows():
        skills = extract_skills(row["skills"])
        with st.container():
            st.markdown(f"### {row['title']}")
            st.markdown(
                f"**Company:** {row['company']}  \n"
                f"**Location:** {row['location']}  \n"
                f"**Contract:** {row['contract_type']}  \n"
                f"**Source:** {row['source']}"
            )

            if skills:
                st.markdown(f"**Skills:** {', '.join(skills[:8])}{'...' if len(skills) > 8 else ''}")

            published = row["publication_date"].strftime("%Y-%m-%d") if pd.notna(row["publication_date"]) else "Unknown"
            salary = row["salary"] if pd.notna(row["salary"]) else "N/A"
            st.markdown(f"**Salary:** {salary}  \n**Published:** {published}")

            st.markdown("---")

    csv_df = filtered[["title", "company", "location", "contract_type", "source", "publication_date", "salary"]]
    csv = csv_df.to_csv(index=False)
    file_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    st.download_button(
        "📥 Download CSV",
        csv,
        file_name=f"job_search_{file_ts}.csv",
        mime="text/csv",
    )
