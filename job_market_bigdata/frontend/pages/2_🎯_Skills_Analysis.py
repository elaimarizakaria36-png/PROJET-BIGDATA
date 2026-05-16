#!/usr/bin/env python3
"""
Skills Analysis Page - Analyze demanded skills in the job market
"""

import os
import warnings
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_jobs

warnings.filterwarnings('ignore')

st.set_page_config(page_title="Skills Analysis", page_icon="🎯", layout="wide")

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


def get_all_skills(df):
    skills = []
    for skills_str in df['skills'].dropna():
        skills.extend(extract_skills(skills_str))
    return skills

st.markdown("""
# 🎯 Skills Analysis
Explore the most demanded technical skills and talent patterns.
"""
)

with st.spinner('Loading jobs...'):
    df = load_all_jobs()

if df.empty:
    st.error('No job data available. Please run the pipeline and refresh.')
    st.stop()

all_skills = get_all_skills(df)
skill_counts = Counter(all_skills)
top_skills = skill_counts.most_common(40)

col1, col2, col3, col4 = st.columns(4)
col1.metric('Unique Skills', len(skill_counts))
col2.metric('Top Skill', top_skills[0][0] if top_skills else 'N/A')
col3.metric('Top Skill Count', top_skills[0][1] if top_skills else 0)
col4.metric('Job Postings', len(df))

st.markdown('---')

if top_skills:
    skills_df = pd.DataFrame(top_skills, columns=['Skill', 'Count'])
    num_skills = st.slider('Display top skills', 5, min(50, len(skills_df)), min(20, len(skills_df)))
    fig = px.bar(
        skills_df.head(num_skills),
        x='Count',
        y='Skill',
        orientation='h',
        template='plotly_dark',
        title=f'Top {num_skills} Most Demanded Skills',
        color='Count',
        color_continuous_scale='Viridis'
    )
    fig.update_layout(height=620, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('---')
    st.subheader('🧠 Skill Categories')
    category_map = {
        'Programming': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'scala', 'r'],
        'Data & Analytics': ['sql', 'spark', 'hadoop', 'kafka', 'tableau', 'power bi', 'look', 'qlik', 'datalake'],
        'Cloud / DevOps': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible', 'jenkins'],
        'AI / ML': ['ai', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'keras', 'nlp', 'scikit-learn'],
    }

    for name, keywords in category_map.items():
        count = sum(
            value for skill, value in skill_counts.items()
            if any(keyword in skill.lower() for keyword in keywords)
        )
        st.metric(name, f'{count} mentions')

    st.markdown('---')
    st.subheader('🔗 Top Skill Combinations')
    combo_counter = Counter()
    for _, row in df[df['skills'].notna()].iterrows():
        skills = extract_skills(row['skills'])
        if len(skills) > 1:
            combo_counter[' + '.join(sorted(skills[:3]))] += 1

    combos = combo_counter.most_common(12)
    if combos:
        combo_df = pd.DataFrame(combos, columns=['Combination', 'Count'])
        fig2 = px.bar(
            combo_df,
            x='Count',
            y='Combination',
            orientation='h',
            template='plotly_dark',
            title='Popular Skill Bundles',
            color='Count',
            color_continuous_scale='Blues'
        )
        fig2.update_layout(height=520, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('---')
    st.subheader('💾 Export Skills Data')
    export_df = pd.DataFrame(top_skills, columns=['Skill', 'Frequency'])
    csv = export_df.to_csv(index=False)
    st.download_button('Download Skills CSV', csv, file_name='skills_analysis.csv', mime='text/csv')
else:
    st.warning('No skills data available for analysis.')
