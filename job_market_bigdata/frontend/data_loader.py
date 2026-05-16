#!/usr/bin/env python3
"""Shared data loading helpers for Streamlit pages."""

from pathlib import Path

import pandas as pd
import streamlit as st

try:
    import pyodbc
except ImportError:
    pyodbc = None


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FALLBACK_CSV = PROJECT_ROOT / "data" / "silver" / "all_sources_cleaned.csv"

EXPECTED_COLUMNS = [
    "id",
    "title",
    "company",
    "location",
    "salary",
    "contract_type",
    "skills",
    "skills_extracted",
    "publication_date",
    "description",
    "source",
    "url",
]


def _normalize_jobs(df):
    if df.empty:
        return df

    df = df.copy()
    if "id" not in df.columns:
        df.insert(0, "id", range(1, len(df) + 1))

    for column in EXPECTED_COLUMNS:
        if column not in df.columns:
            df[column] = ""

    df["publication_date"] = pd.to_datetime(df["publication_date"], errors="coerce")
    df["skills"] = df["skills"].fillna("").astype(str)
    df["skills_extracted"] = df["skills_extracted"].fillna(df["skills"]).astype(str)
    df["source"] = df["source"].fillna("CSV")
    return df


@st.cache_data(ttl=300)
def load_jobs_from_csv():
    if not FALLBACK_CSV.exists():
        st.error(f"Fallback CSV not found: {FALLBACK_CSV}")
        return pd.DataFrame()

    try:
        return _normalize_jobs(pd.read_csv(FALLBACK_CSV, encoding="utf-8-sig"))
    except Exception as e:
        st.error(f"Failed to load fallback CSV: {e}")
        return pd.DataFrame()


def _connect_to_sql(db_config):
    if pyodbc is None:
        return None

    conn_str = (
        f"Driver={{ODBC Driver 17 for SQL Server}};"
        f"Server={db_config['server']};"
        f"Database={db_config['database']};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, timeout=5)


@st.cache_data(ttl=300)
def load_jobs(db_config):
    try:
        conn = _connect_to_sql(db_config)
        if conn is None:
            st.warning("pyodbc is not installed. Loading local CSV data instead.")
            return load_jobs_from_csv()

        try:
            query = "SELECT * FROM Jobs ORDER BY publication_date DESC"
            df = pd.read_sql(query, conn)
        finally:
            conn.close()

        if df.empty:
            st.warning("SQL Server returned no rows. Loading local CSV data instead.")
            return load_jobs_from_csv()

        return _normalize_jobs(df)
    except Exception as e:
        st.warning(f"SQL Server unavailable. Loading local CSV data instead: {e}")
        return load_jobs_from_csv()
