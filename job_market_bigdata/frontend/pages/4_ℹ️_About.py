#!/usr/bin/env python3
"""
About & Documentation Page
"""

import streamlit as st

st.set_page_config(page_title="About", page_icon="ℹ️", layout="wide")

CSS = """
<style>
body {background-color: #0E1117; color: #e5e7eb;}
.stApp {background: linear-gradient(180deg, #111827 0%, #0b1220 100%);}
.stMarkdown p, .stMarkdown li {color: #d1d5db;}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {color: #ffffff;}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

st.markdown("""
# ℹ️ About Job Market Analytics Platform

**Job Market Analytics Platform** provides real-time insight into IT & AI hiring trends using an end-to-end Big Data pipeline.

---

## 🚀 What this platform delivers
- **Interactive Dashboard** for the job market
- **Advanced Search** with skills, location and contract filters
- **Skills Intelligence** to identify high-demand competencies
- **Market Trends** with AI, geographic and company analytics
- **Export Friendly** CSV download capability

## 🧠 Core Features
- Real-time job scraping and enrichment
- Career-focused trend analysis
- Dark-theme modern dashboard experience
- AI-driven skills recommendations

## 📦 Architecture
- **Bronze** raw data ingestion
- **Silver** cleaning and enrichment
- **Gold** analytics and aggregated datasets
- **SQL Server** data warehouse for dashboard consumption

## 🛠️ Tech Stack
- Python 3
- Streamlit for frontend
- Plotly for charts
- SQL Server + PyODBC for storage
- Docker for deployment

## 📌 How to use
1. Run the data pipeline to populate the Jobs table
2. Open the Streamlit dashboard
3. Use filters, tabs and search to explore market intelligence
4. Export results for reporting or analysis

## 📈 Insights you can get
- Most demanded skills
- AI hiring growth
- Top locations and companies
- Salary coverage and contract type breakdown

## ✅ Notes
- Salary data may be incomplete depending on source
- Skill matching is extracted from job descriptions and requirement lists
- Data refresh depends on the ETL pipeline schedule

---

If you need a custom dashboard view or new visualization, update the Streamlit page modules or add a new page under `frontend/pages`.
"""
)
