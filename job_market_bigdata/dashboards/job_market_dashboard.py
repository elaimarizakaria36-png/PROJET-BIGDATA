#!/usr/bin/env python3
"""
Job Market Analytics Dashboard
Interactive Streamlit dashboard for visualizing job market data
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pyodbc
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Job Market Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection configuration
DB_CONFIG = {
    'server': os.getenv('SQL_SERVER', 'DESKTOP-GSG7AD1\\SQLEXPRESS'),
    'database': os.getenv('SQL_DATABASE', 'JobMarketDW'),
    'username': os.getenv('SQL_USERNAME', None),
    'password': os.getenv('SQL_PASSWORD', None),
    'driver': '{ODBC Driver 17 for SQL Server}',
    'trusted_connection': True
}

@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_database_connection():
    """Create database connection with caching"""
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
        st.error(f"Database connection failed: {str(e)}")
        return None

@st.cache_data(ttl=300)
def load_jobs_data():
    """Load jobs data from database"""
    conn = get_database_connection()
    if not conn:
        return pd.DataFrame()

    try:
        query = """
        SELECT
            id, title, company, location, salary, contract_type,
            skills, publication_date, source
        FROM Jobs
        ORDER BY publication_date DESC
        """
        df = pd.read_sql(query, conn)
        conn.close()

        # Data preprocessing
        df['publication_date'] = pd.to_datetime(df['publication_date'])

        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def create_overview_metrics(df):
    """Create overview metrics cards"""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_jobs = len(df)
        st.metric("Total Jobs", f"{total_jobs:,}")

    with col2:
        unique_companies = df['company'].nunique()
        st.metric("Companies", f"{unique_companies:,}")

    with col3:
        avg_jobs_per_company = total_jobs / unique_companies if unique_companies > 0 else 0
        st.metric("Avg Jobs/Company", f"{avg_jobs_per_company:.1f}")

    with col4:
        sources = df['source'].nunique()
        st.metric("Data Sources", sources)

def create_jobs_by_source_chart(df):
    """Create jobs by source chart"""
    source_counts = df['source'].value_counts().reset_index()
    source_counts.columns = ['Source', 'Count']

    fig = px.bar(
        source_counts,
        x='Source',
        y='Count',
        title='Jobs by Source',
        color='Source',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig.update_layout(showlegend=False)
    return fig

def create_top_companies_chart(df):
    """Create top companies chart"""
    top_companies = df['company'].value_counts().head(15).reset_index()
    top_companies.columns = ['Company', 'Jobs']

    fig = px.bar(
        top_companies,
        x='Jobs',
        y='Company',
        orientation='h',
        title='Top 15 Companies by Job Count',
        color='Jobs',
        color_continuous_scale='Blues'
    )
    fig.update_layout(yaxis={'categoryorder':'total ascending'})
    return fig

def create_contract_type_distribution(df):
    """Create contract type distribution chart"""
    contract_counts = df['contract_type'].value_counts().reset_index()
    contract_counts.columns = ['Contract Type', 'Count']

    fig = px.pie(
        contract_counts,
        values='Count',
        names='Contract Type',
        title='Contract Type Distribution',
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    return fig

def create_location_analysis(df):
    """Create location analysis chart"""
    location_counts = df['location'].value_counts().head(20).reset_index()
    location_counts.columns = ['Location', 'Jobs']

    fig = px.bar(
        location_counts,
        x='Jobs',
        y='Location',
        orientation='h',
        title='Top 20 Locations by Job Count',
        color='Jobs',
        color_continuous_scale='Greens'
    )
    fig.update_layout(yaxis={'categoryorder':'total ascending'})
    return fig

def create_temporal_analysis(df):
    """Create temporal analysis chart"""
    # Group by date
    daily_jobs = df.groupby(df['publication_date'].dt.date).size().reset_index()
    daily_jobs.columns = ['Date', 'Jobs']
    daily_jobs['Date'] = pd.to_datetime(daily_jobs['Date'])

    fig = px.line(
        daily_jobs,
        x='Date',
        y='Jobs',
        title='Job Publications Over Time',
        markers=True
    )
    fig.update_xaxes(tickformat='%Y-%m-%d')
    return fig

def create_skills_analysis(df):
    """Create skills analysis visualization"""
    # Extract skills from skills_extracted column
    all_skills = []
    for skills_str in df['skills_extracted'].dropna():
        if skills_str and skills_str != '[]':
            try:
                # Assuming skills are stored as comma-separated values
                skills = [s.strip().strip('[]"\'') for s in skills_str.split(',')]
                all_skills.extend(skills)
            except:
                continue

    if all_skills:
        skills_df = pd.Series(all_skills).value_counts().head(20).reset_index()
        skills_df.columns = ['Skill', 'Count']

        fig = px.bar(
            skills_df,
            x='Count',
            y='Skill',
            orientation='h',
            title='Top 20 Skills in Demand',
            color='Count',
            color_continuous_scale='Reds'
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        return fig
    else:
        return None

def main():
    """Main dashboard function"""
    st.title("📊 Job Market Analytics Dashboard")
    st.markdown("---")

    # Load data
    with st.spinner("Loading data from database..."):
        df = load_jobs_data()

    if df.empty:
        st.error("No data available. Please run the data pipeline first.")
        return

    # Sidebar filters
    st.sidebar.header("Filters")

    # Date range filter
    min_date = df['publication_date'].min().date()
    max_date = df['publication_date'].max().date()

    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Source filter
    sources = sorted(df['source'].unique())
    selected_sources = st.sidebar.multiselect(
        "Sources",
        sources,
        default=sources
    )

    # Contract type filter
    contract_types = sorted(df['contract_type'].unique())
    selected_contracts = st.sidebar.multiselect(
        "Contract Types",
        contract_types,
        default=contract_types
    )

    # Apply filters
    mask = (
        (df['publication_date'].dt.date >= date_range[0]) &
        (df['publication_date'].dt.date <= date_range[1]) &
        (df['source'].isin(selected_sources)) &
        (df['contract_type'].isin(selected_contracts))
    )
    filtered_df = df[mask]

    # Overview metrics
    st.header("📈 Overview")
    create_overview_metrics(filtered_df)
    st.markdown("---")

    # Charts section
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Jobs by Source")
        fig_source = create_jobs_by_source_chart(filtered_df)
        st.plotly_chart(fig_source, use_container_width=True)

        st.subheader("Contract Type Distribution")
        fig_contract = create_contract_type_distribution(filtered_df)
        st.plotly_chart(fig_contract, use_container_width=True)

    with col2:
        st.subheader("Top Companies")
        fig_companies = create_top_companies_chart(filtered_df)
        st.plotly_chart(fig_companies, use_container_width=True)

        st.subheader("Top Locations")
        fig_locations = create_location_analysis(filtered_df)
        st.plotly_chart(fig_locations, use_container_width=True)

    # Temporal analysis
    st.header("📅 Temporal Analysis")
    fig_temporal = create_temporal_analysis(filtered_df)
    st.plotly_chart(fig_temporal, use_container_width=True)

    # Skills analysis
    st.header("🎯 Skills Analysis")
    fig_skills = create_skills_analysis(filtered_df)
    if fig_skills:
        st.plotly_chart(fig_skills, use_container_width=True)
    else:
        st.info("Skills data not available for analysis")

    # Data table
    st.header("📋 Raw Data")
    st.dataframe(
        filtered_df[['title', 'company', 'location', 'contract_type', 'source', 'publication_date']],
        use_container_width=True
    )

    # Footer
    st.markdown("---")
    st.markdown("*Dashboard last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*")

if __name__ == "__main__":
    main()