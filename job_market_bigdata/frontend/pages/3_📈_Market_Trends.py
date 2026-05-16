#!/usr/bin/env python3
"""
Market Trends & Analytics Page - Analyze market trends and AI evolution
"""

import os
import warnings
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_jobs

warnings.filterwarnings('ignore')

st.set_page_config(page_title="Market Trends", page_icon="📈", layout="wide")

CSS = """
<style>
body {background-color: #0E1117; color: #e5e7eb;}
.stApp {background: linear-gradient(180deg, #111827 0%, #0b1220 100%);}
.stButton > button {background: linear-gradient(135deg, #00BFFF 0%, #7B61FF 100%); color: white; border-radius: 12px;}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

DB_CONFIG = {
    'server': os.getenv('SQL_SERVER', 'DESKTOP-GSG7AD1\\SQLEXPRESS'),
    'database': os.getenv('SQL_DATABASE', 'JobMarketDW'),
    'driver': '{ODBC Driver 17 for SQL Server}',
    'trusted_connection': True,
}

@st.cache_data(ttl=300)
def load_all_jobs():
    return load_jobs(DB_CONFIG)


def extract_skills(skills_str):
    if not skills_str or skills_str == '[]':
        return []
    skills_text = str(skills_str).replace('[', '').replace(']', '').replace('"', '').replace("'", '')
    return [skill.strip() for skill in skills_text.split(',') if skill.strip()]


def get_ai_jobs(df):
    keywords = ['ai', 'machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch', 'data scientist', 'ml']
    mask = df['title'].fillna('').str.contains('|'.join(keywords), case=False, na=False) | df['skills'].fillna('').str.contains('|'.join(keywords), case=False, na=False)
    return df[mask].copy()

st.markdown("""
# 📈 Market Trends
Track market momentum, AI growth and geographic hiring patterns.
"""
)

with st.spinner('Loading market data...'):
    df = load_all_jobs()

if df.empty:
    st.error('No job data available. Please run the pipeline and refresh.')
    st.stop()

ai_jobs = get_ai_jobs(df)

overview1, overview2, overview3, overview4 = st.columns(4)
overview1.metric('Total Jobs', len(df))
overview2.metric('AI Jobs', len(ai_jobs))
overview3.metric('Top Locations', df['location'].nunique())
overview4.metric('Top Companies', df['company'].nunique())

st.markdown('---')

tabs = st.tabs(['Overall Trends', 'AI Jobs', 'Locations', 'Companies'])

with tabs[0]:
    daily = df.groupby(df['publication_date'].dt.date).size().reset_index(name='Jobs')
    daily['Date'] = pd.to_datetime(daily['publication_date'])
    fig = px.line(daily, x='Date', y='Jobs', template='plotly_dark', markers=True, title='Daily Job Posts')
    fig.update_layout(height=520, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig, use_container_width=True)

    weekly = df.groupby(df['publication_date'].dt.isocalendar().week).size().reset_index(name='Jobs')
    fig2 = px.area(weekly, x='week', y='Jobs', template='plotly_dark', title='Weekly Job Trend', color_discrete_sequence=['#00BFFF'])
    fig2.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig2, use_container_width=True)

with tabs[1]:
    st.metric('AI Job Share', f"{(len(ai_jobs)/len(df)*100 if len(df) else 0):.1f}%")
    st.metric('AI Companies', ai_jobs['company'].nunique())
    st.metric('AI Sources', ai_jobs['source'].nunique())

    ai_daily = ai_jobs.groupby(ai_jobs['publication_date'].dt.date).size().reset_index(name='AI Jobs')
    ai_daily['Date'] = pd.to_datetime(ai_daily['publication_date'])
    fig3 = px.line(ai_daily, x='Date', y='AI Jobs', template='plotly_dark', markers=True, title='AI Job Postings Over Time', color_discrete_sequence=['#FF7F0E'])
    fig3.update_layout(height=520, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig3, use_container_width=True)

with tabs[2]:
    location_counts = df['location'].value_counts().head(15).reset_index()
    location_counts.columns = ['Location', 'Count']
    fig4 = px.bar(location_counts, x='Count', y='Location', orientation='h', template='plotly_dark', title='Top Hiring Locations', color='Count', color_continuous_scale='Blues')
    fig4.update_layout(height=520, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig4, use_container_width=True)

    ai_locations = ai_jobs['location'].value_counts().head(10).reset_index()
    ai_locations.columns = ['Location', 'Count']
    fig5 = px.bar(ai_locations, x='Count', y='Location', orientation='h', template='plotly_dark', title='Top AI Job Locations', color='Count', color_continuous_scale='Oranges')
    fig5.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig5, use_container_width=True)

with tabs[3]:
    top_companies = df['company'].value_counts().head(20).reset_index()
    top_companies.columns = ['Company', 'Jobs']
    top_companies['AI Jobs'] = top_companies['Company'].apply(lambda c: len(ai_jobs[ai_jobs['company'] == c]))
    top_companies['AI %'] = (top_companies['AI Jobs'] / top_companies['Jobs'] * 100).round(1)

    fig6 = px.bar(top_companies, x='Jobs', y='Company', orientation='h', template='plotly_dark', title='Top Hiring Companies', color='Jobs', color_continuous_scale='Teal')
    fig6.update_layout(height=520, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig6, use_container_width=True)

    st.markdown('---')
    st.dataframe(top_companies[['Company', 'Jobs', 'AI Jobs', 'AI %']].reset_index(drop=True), use_container_width=True, height=360)
