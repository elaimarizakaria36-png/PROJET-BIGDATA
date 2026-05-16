#!/usr/bin/env python3
"""
Job Market Analytics Platform - Streamlit Frontend
Modern dashboard with sidebar navigation, KPI cards, dark theme, and AI insights.
"""

import os
import warnings
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

try:
    import pyodbc
except ImportError:
    pyodbc = None

warnings.filterwarnings('ignore')

st.set_page_config(
    page_title="Job Market Analytics Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    body {
        background-color: #0E1117;
        color: #e5e7eb;
    }

    .stApp {
        background: radial-gradient(circle at top left, rgba(0,191,255,0.12), transparent 25%),
                    linear-gradient(180deg, #0E1117 0%, #111827 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #0b1220 100%);
        color: #f8fafc;
    }

    .stButton > button {
        background: linear-gradient(135deg, #00BFFF 0%, #7B61FF 100%);
        color: #ffffff;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1rem;
        box-shadow: 0 12px 24px rgba(0, 191, 255, 0.25);
    }

    .stButton > button:hover {
        transform: translateY(-1px);
    }

    .stTextInput>div>div>input,
    .stSelectbox>div>div>div>select,
    .stMultiselect>div>div>div>div>div>input {
        background: #111827;
        color: #e5e7eb;
        border: 1px solid #374151;
        border-radius: 10px;
    }

    .stDataFrame>div>div>div>div {
        background: #0F172A;
    }

    .stMetric {
        background: #111827 !important;
        border-radius: 18px !important;
        color: #e5e7eb !important;
        border: 1px solid #1f2937 !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.18) !important;
    }

    .stMetric label {
        color: #9ca3af !important;
    }

    .stMetric [data-testid="metric-value"] {
        color: #ffffff !important;
    }

    .streamlit-expanderHeader {
        background: #111827;
        border: 1px solid #374151;
        border-radius: 12px;
    }

    h1, h2, h3, h4, h5 {
        color: #ffffff;
    }

    hr {
        border: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, #00BFFF, transparent);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_CONFIG = {
    'server': os.getenv('SQL_SERVER', 'DESKTOP-GSG7AD1\\SQLEXPRESS'),
    'database': os.getenv('SQL_DATABASE', 'JobMarketDW'),
    'driver': '{ODBC Driver 17 for SQL Server}',
    'trusted_connection': True,
}

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FALLBACK_CSV = PROJECT_ROOT / 'data' / 'silver' / 'all_sources_cleaned.csv'
EXPECTED_COLUMNS = [
    'id',
    'title',
    'company',
    'location',
    'salary',
    'contract_type',
    'skills',
    'skills_extracted',
    'publication_date',
    'source',
]

def get_database_connection():
    if pyodbc is None:
        st.warning('pyodbc is not installed. Loading local CSV data instead.')
        return None

    try:
        conn_str = (
            f"Driver={{ODBC Driver 17 for SQL Server}};"
            f"Server={DB_CONFIG['server']};"
            f"Database={DB_CONFIG['database']};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        return pyodbc.connect(conn_str, timeout=5)
    except Exception as e:
        st.warning(f"Database connection failed, loading local CSV data instead: {e}")
        return None

@st.cache_data(ttl=300)
def load_jobs_from_csv():
    if not FALLBACK_CSV.exists():
        st.error(f'Fallback CSV not found: {FALLBACK_CSV}')
        return pd.DataFrame()

    try:
        df = pd.read_csv(FALLBACK_CSV, encoding='utf-8-sig')
    except Exception as e:
        st.error(f'Failed to load fallback CSV: {e}')
        return pd.DataFrame()

    if 'skills_extracted' not in df.columns:
        df['skills_extracted'] = df.get('skills', '').astype(str)

    if 'id' not in df.columns:
        df.insert(0, 'id', range(1, len(df) + 1))

    for column in EXPECTED_COLUMNS:
        if column not in df.columns:
            df[column] = ''

    df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')
    df['skills'] = df['skills'].fillna('').astype(str)
    df['skills_extracted'] = df['skills_extracted'].fillna(df['skills']).astype(str)
    df['source'] = df['source'].fillna('CSV')
    return df[EXPECTED_COLUMNS]


@st.cache_data(ttl=300)
def load_jobs_from_sql():
    conn = get_database_connection()
    if conn is None:
        return pd.DataFrame()

    query = """
    SELECT id, title, company, location, salary, contract_type, skills, skills_extracted, publication_date, source
    FROM Jobs
    ORDER BY publication_date DESC
    """
    try:
        df = pd.read_sql(query, conn)
    except Exception as e:
        st.warning(f'Failed to query SQL Server, loading local CSV data instead: {e}')
        df = pd.DataFrame()
    finally:
        conn.close()

    if df.empty:
        return df

    df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')
    return df


def load_all_jobs():
    df = load_jobs_from_sql()
    if df.empty:
        df = load_jobs_from_csv()
    return df


def extract_skills_list(skills_str):
    if not skills_str or skills_str == '[]':
        return []
    skills_text = str(skills_str).replace('[', '').replace(']', '').replace('"', '').replace("'", '')
    return [s.strip() for s in skills_text.split(',') if s.strip()]


def format_large_number(value):
    try:
        value = float(value)
        if value >= 1000000:
            return f"{value/1000000:.1f}M"
        if value >= 1000:
            return f"{value/1000:.1f}K"
        return f"{int(value):,}"
    except Exception:
        return str(value)


def apply_sidebar_filters(df):
    st.sidebar.markdown(
        """
        <div style='padding: 16px; border-radius: 16px; background: linear-gradient(180deg, #0b1220, #111827);'>
            <h2 style='color: #ffffff; margin: 0;'>Job Market Analytics</h2>
            <p style='color: #9ca3af; margin: 5px 0 0;'>Modern dashboard with analytics filters.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.selectbox(
        'Navigation',
        ['Dashboard', 'Jobs', 'Skills', 'Analytics', 'AI Insights', 'Settings'],
    )

    st.sidebar.markdown('---')
    st.sidebar.markdown('### Dynamic filters')

    valid_dates = df['publication_date'].dropna()
    if valid_dates.empty:
        today = pd.Timestamp.today().date()
        min_date = today
        max_date = today
    else:
        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()
    date_range = st.sidebar.date_input(
        'Date range',
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    locations = sorted(df['location'].dropna().unique())
    selected_locations = st.sidebar.multiselect('Locations', locations, default=locations[:6])

    skills = sorted(
        set(
            skill
            for skills_str in df['skills_extracted'].dropna()
            for skill in extract_skills_list(skills_str)
        )
    )
    selected_skills = st.sidebar.multiselect('Skills', skills, default=skills[:8])

    sources = sorted(df['source'].dropna().unique())
    selected_sources = st.sidebar.multiselect('Sources', sources, default=sources)

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date

    filtered_df = df[
        df['publication_date'].isna()
        | (
            (df['publication_date'].dt.date >= start_date)
            & (df['publication_date'].dt.date <= end_date)
        )
    ]
    if selected_locations:
        filtered_df = filtered_df[filtered_df['location'].isin(selected_locations)]
    if selected_sources:
        filtered_df = filtered_df[filtered_df['source'].isin(selected_sources)]
    if selected_skills:
        filtered_df = filtered_df[filtered_df['skills_extracted'].apply(
            lambda x: any(skill.lower() in str(x).lower() for skill in selected_skills)
        )]

    st.sidebar.markdown('---')
    st.sidebar.markdown('### Quick summary')
    st.sidebar.metric('Jobs', len(filtered_df))
    st.sidebar.metric('Sources', len(selected_sources))
    st.sidebar.metric('Locations', len(selected_locations))
    st.sidebar.markdown('---')

    return page, filtered_df, start_date, end_date, selected_locations, selected_skills, selected_sources


def display_kpis(df):
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('Total Jobs', format_large_number(len(df)))
    col2.metric('Companies', format_large_number(df['company'].nunique()))
    col3.metric('Cities', format_large_number(df['location'].nunique()))
    col4.metric('Sources', format_large_number(df['source'].nunique()))


def display_top_companies(df):
    top_companies = df['company'].value_counts().head(10).reset_index()
    top_companies.columns = ['Company', 'Count']
    fig = px.bar(
        top_companies,
        x='Count',
        y='Company',
        orientation='h',
        title='Top Companies',
        template='plotly_dark',
        color='Count',
        color_continuous_scale='Blues',
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def display_top_skills(df):
    all_skills = []
    for skills_str in df['skills_extracted'].dropna():
        all_skills.extend(extract_skills_list(skills_str))
    if not all_skills:
        st.info('No skills available')
        return None
    skill_counts = pd.Series(all_skills).value_counts().head(15).reset_index()
    skill_counts.columns = ['Skill', 'Count']
    fig = px.bar(
        skill_counts,
        x='Count',
        y='Skill',
        orientation='h',
        title='Top Skills in Demand',
        template='plotly_dark',
        color='Count',
        color_continuous_scale='Viridis',
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def display_jobs_by_city(df):
    city_counts = df['location'].value_counts().head(15).reset_index()
    city_counts.columns = ['City', 'Count']
    fig = px.bar(
        city_counts,
        x='Count',
        y='City',
        orientation='h',
        title='Jobs by City',
        template='plotly_dark',
        color='Count',
        color_continuous_scale='Amp',
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def display_salary_distribution(df):
    salary_df = df[df['salary'].notna()].copy()
    salary_df['salary_clean'] = salary_df['salary'].astype(str).str.replace('[^0-9]', '', regex=True)
    salary_df = salary_df[salary_df['salary_clean'] != '']
    salary_df['salary_clean'] = pd.to_numeric(salary_df['salary_clean'], errors='coerce')
    if salary_df.empty:
        st.warning('No salary data available.')
        return None
    fig = px.histogram(
        salary_df,
        x='salary_clean',
        nbins=25,
        title='Salary Distribution',
        template='plotly_dark',
        color_discrete_sequence=['#00BFFF'],
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def display_source_distribution(df):
    source_counts = df['source'].value_counts().reset_index()
    source_counts.columns = ['Source', 'Count']
    fig = px.pie(
        source_counts,
        names='Source',
        values='Count',
        title='Source Distribution',
        template='plotly_dark',
        color_discrete_sequence=px.colors.qualitative.Set3,
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def display_publication_trends(df):
    trend_df = df.groupby(df['publication_date'].dt.date).size().reset_index(name='Jobs')
    fig = px.line(
        trend_df,
        x='publication_date',
        y='Jobs',
        title='Publication Trend',
        template='plotly_dark',
        markers=True,
        color_discrete_sequence=['#7B61FF'],
    )
    fig.update_layout(height=420, plot_bgcolor='#0E1117', paper_bgcolor='#0E1117')
    return fig


def summarize_ai_trends(df):
    ai_filter = df['skills_extracted'].astype(str).str.contains(
        'ai|machine learning|deep learning|tensorflow|pytorch|nlp',
        case=False,
        na=False,
    )
    ai_df = df[ai_filter]
    top_ai_skills = []
    for skills_str in ai_df['skills_extracted'].dropna():
        top_ai_skills.extend(extract_skills_list(skills_str))
    ai_skill_counts = pd.Series(top_ai_skills).value_counts().head(10)
    return ai_df, ai_skill_counts


def ai_chatbot_answer(question):
    text = question.lower()
    if 'skills' in text:
        return 'AI and data skills are in demand: Python, SQL, cloud, ML, and NLP.'
    if 'city' in text or 'location' in text:
        return 'Top cities for tech jobs are often major capitals and digital hubs.'
    if 'salary' in text:
        return 'Salary data is partial; filter by salary fields when available.'
    if 'ai' in text or 'ml' in text:
        return 'Most requested AI roles are Data Scientist, ML Engineer, and AI Engineer.'
    return 'Ask a specific question about skills, cities, or job trends.'


def display_dashboard(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: linear-gradient(135deg, #111827, #0b1220); margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Dashboard</h1>
            <p style='color: #9ca3af; margin: 0;'>Main view with KPI, charts, and job market trends.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    display_kpis(df)
    st.markdown('---')
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(display_top_companies(df), use_container_width=True)
    with col2:
        chart = display_top_skills(df)
        if chart is not None:
            st.plotly_chart(chart, use_container_width=True)
    st.markdown('---')
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(display_jobs_by_city(df), use_container_width=True)
    with col4:
        chart = display_salary_distribution(df)
        if chart is not None:
            st.plotly_chart(chart, use_container_width=True)
    st.markdown('---')
    st.plotly_chart(display_publication_trends(df), use_container_width=True)


def display_jobs(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: #111827; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Jobs</h1>
            <p style='color: #9ca3af; margin: 0;'>Filtered job list and export options.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    search_title = st.text_input('Title', '')
    search_company = st.text_input('Company', '')
    search_location = st.text_input('Location', '')
    search_skill = st.text_input('Skill', '')

    filtered = df.copy()
    if search_title:
        filtered = filtered[filtered['title'].str.contains(search_title, case=False, na=False)]
    if search_company:
        filtered = filtered[filtered['company'].str.contains(search_company, case=False, na=False)]
    if search_location:
        filtered = filtered[filtered['location'].str.contains(search_location, case=False, na=False)]
    if search_skill:
        filtered = filtered[filtered['skills_extracted'].str.contains(search_skill, case=False, na=False)]

    st.markdown(f'**Results:** {len(filtered)}')
    st.dataframe(filtered[['title', 'company', 'location', 'contract_type', 'source', 'publication_date']], use_container_width=True, height=520)
    csv = filtered.to_csv(index=False)
    st.download_button('Download results', csv, file_name='job_search.csv', mime='text/csv')


def display_skills(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: #111827; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Skills</h1>
            <p style='color: #9ca3af; margin: 0;'>Skills analysis with demand ranking.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.plotly_chart(display_top_skills(df), use_container_width=True)
    st.plotly_chart(display_jobs_by_city(df), use_container_width=True)
    ai_df, ai_skill_counts = summarize_ai_trends(df)
    if not ai_skill_counts.empty:
        st.subheader('Top AI Skills')
        st.bar_chart(ai_skill_counts)


def display_analytics(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: #111827; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Analytics</h1>
            <p style='color: #9ca3af; margin: 0;'>Market reports and core indicators.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(display_top_companies(df), use_container_width=True)
    with col2:
        st.plotly_chart(display_source_distribution(df), use_container_width=True)
    st.markdown('---')
    st.plotly_chart(display_publication_trends(df), use_container_width=True)


def display_ai_insights(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: #111827; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>AI Insights</h1>
            <p style='color: #9ca3af; margin: 0;'>Intelligent guidance and job market assistant.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    ai_df, ai_skill_counts = summarize_ai_trends(df)
    st.info(f'{len(ai_df)} AI-related jobs detected.')
    if not ai_skill_counts.empty:
        st.subheader('AI skill trends')
        st.bar_chart(ai_skill_counts)
    else:
        st.warning('No AI skills detected.')

    question = st.text_area('AI Assistant', '', placeholder='Ask about skills, cities, or salaries')
    if question:
        st.success(ai_chatbot_answer(question))


def display_settings(df):
    st.markdown(
        """
        <div style='padding: 24px; border-radius: 20px; background: #111827; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Settings</h1>
            <p style='color: #9ca3af; margin: 0;'>Configuration and instructions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('**SQL Configuration**')
    st.write({
        'server': DB_CONFIG['server'],
        'database': DB_CONFIG['database'],
        'trusted_connection': DB_CONFIG['trusted_connection'],
    })
    st.markdown('---')
    st.markdown('**Quick start**')
    st.markdown('- Run `python main.py` to rebuild the backend pipeline.')
    st.markdown('- Run `streamlit run app.py` from the frontend folder to restart the dashboard.')
    st.markdown('- Use the sidebar filters to explore the job market.')


def main():
    st.markdown(
        """
        <div style='padding: 28px; border-radius: 24px; background: linear-gradient(135deg, #111827, #0b1220); margin-bottom: 24px;'>
            <h1 style='color: #ffffff; margin-bottom: 8px;'>Job Market Big Data Analytics</h1>
            <p style='color: #9ca3af; margin: 0;'>Modern, responsive dashboard with AI insights.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.spinner('Loading data...'):
        df = load_all_jobs()

    if df.empty:
        st.error('No data available. Run the backend data pipeline first.')
        return

    page, filtered_df, start_date, end_date, cities, skills, sources = apply_sidebar_filters(df)

    if page == 'Dashboard':
        display_dashboard(filtered_df)
    elif page == 'Jobs':
        display_jobs(filtered_df)
    elif page == 'Skills':
        display_skills(filtered_df)
    elif page == 'Analytics':
        display_analytics(filtered_df)
    elif page == 'AI Insights':
        display_ai_insights(filtered_df)
    else:
        display_settings(filtered_df)

    with st.expander('Filter details'):
        st.write('Dates:', start_date, '→', end_date)
        st.write('Locations:', cities)
        st.write('Skills:', skills)
        st.write('Sources:', sources)


if __name__ == '__main__':
    main()
