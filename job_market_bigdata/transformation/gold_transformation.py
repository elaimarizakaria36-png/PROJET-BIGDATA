#!/usr/bin/env python3
"""
Gold Layer Analytics
Generate KPIs, analytics tables, and insights from cleaned data
"""

import pandas as pd
import numpy as np
import logging
import re
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

# Allow running this module directly by ensuring `job_market_bigdata` package root is on sys.path.
import sys
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

logger = logging.getLogger(__name__)

# Some analyses in this repo are written for categorical “skills_extracted” formats.
# Keep gold generation resilient to missing/invalid columns so the pipeline can still run.


class GoldLayer:
    """Gold layer analytics and KPI generation"""

    def __init__(self):
        self.silver_path = Path(__file__).parent.parent / "data" / "silver"
        self.gold_path = Path(__file__).parent.parent / "data" / "gold"
        self.gold_path.mkdir(parents=True, exist_ok=True)

    def load_silver_data(self):
        """Load cleaned data from silver layer"""
        csv_file = self.silver_path / "all_sources_cleaned.csv"
        if not csv_file.exists():
            logger.error("Silver layer data not found")
            return pd.DataFrame()

        try:
            df = pd.read_csv(csv_file, encoding='utf-8-sig')
            logger.info(f"Loaded {len(df)} records from silver layer")
            return df
        except Exception as e:
            logger.error(f"Error loading silver data: {str(e)}")
            return pd.DataFrame()

    def create_jobs_by_source(self, df):
        """Create analytics: Jobs by source"""
        logger.info("Creating jobs by source analytics...")

        source_stats = df.groupby('source').agg({
            'title': 'count',
            'company': 'nunique',
            'location': 'nunique'
        }).reset_index()

        source_stats.columns = ['source', 'total_jobs', 'unique_companies', 'unique_locations']

        # Save to gold layer
        self.save_analytics(source_stats, "jobs_by_source")
        return source_stats

    def create_jobs_by_category(self, df):
        """Create analytics: Jobs by category/skill area"""
        logger.info("Creating jobs by category analytics...")

        # Extract categories from skills
        if 'skills_extracted' not in df.columns:
            # Downstream will fail if we cannot categorize; return empty analytics.
            empty = pd.DataFrame({'categories': [], 'job_count': []})
            self.save_analytics(empty, "jobs_by_category")
            return empty

        def extract_categories(skills_str):
            if not skills_str or pd.isna(skills_str):
                return []

            categories = []
            if 'Programming Languages:' in skills_str:
                categories.append('Programming')
            if 'Data Science:' in skills_str:
                categories.append('Data Science')
            if 'Big Data:' in skills_str:
                categories.append('Big Data')
            if 'Databases:' in skills_str:
                categories.append('Databases')
            if 'Cloud:' in skills_str:
                categories.append('Cloud')
            if 'BI Tools:' in skills_str:
                categories.append('Business Intelligence')
            if 'DevOps:' in skills_str:
                categories.append('DevOps')
            if 'AI/ML:' in skills_str:
                categories.append('AI/ML')

            return categories

        # Create category columns
        if 'skills_extracted' not in df.columns:
            df['skills_extracted'] = ''
        df['categories'] = df['skills_extracted'].apply(extract_categories)


        # Explode categories for counting
        category_df = df.explode('categories')
        category_stats = category_df.groupby('categories').size().reset_index(name='job_count')
        category_stats = category_stats.sort_values('job_count', ascending=False)

        # Save to gold layer
        self.save_analytics(category_stats, "jobs_by_category")
        return category_stats

    def create_top_companies(self, df):
        """Create analytics: Top companies by job postings"""
        logger.info("Creating top companies analytics...")

        company_stats = df.groupby('company').agg({
            'title': 'count',
            'location': lambda x: ', '.join(x.unique()[:3]),  # Top 3 locations
            'source': lambda x: ', '.join(x.unique())
        }).reset_index()

        company_stats.columns = ['company', 'job_count', 'locations', 'sources']
        company_stats = company_stats.sort_values('job_count', ascending=False).head(20)

        # Save to gold layer
        self.save_analytics(company_stats, "top_companies")
        return company_stats

    def create_location_analysis(self, df):
        """Create analytics: Jobs by location"""
        logger.info("Creating location analysis...")

        location_stats = df.groupby('location').agg({
            'title': 'count',
            'company': 'nunique',
            'source': 'nunique'
        }).reset_index()

        location_stats.columns = ['location', 'total_jobs', 'unique_companies', 'sources_count']
        location_stats = location_stats.sort_values('total_jobs', ascending=False)

        # Save to gold layer
        self.save_analytics(location_stats, "location_analysis")
        return location_stats

    def create_salary_analysis(self, df):
        """Create analytics: Salary analysis"""
        logger.info("Creating salary analysis...")

        # Extract numeric salaries (simplified - in real scenario would need better parsing)
        def extract_salary_range(salary_str):
            if not salary_str or pd.isna(salary_str):
                return None

            # Simple extraction - look for numbers
            numbers = re.findall(r'\d+', str(salary_str))
            if numbers:
                return int(numbers[0])  # Take first number as approximate
            return None

        df['salary_numeric'] = df['salary'].apply(extract_salary_range)

        # Salary statistics
        salary_stats = df[df['salary_numeric'].notna()].agg({
            'salary_numeric': ['count', 'mean', 'median', 'min', 'max']
        }).round(0)

        # Normalize shape to a single-row dataframe with 5 columns.
        salary_stats = salary_stats.T.reset_index(drop=True).T
        salary_stats.columns = ['count', 'mean', 'median', 'min', 'max']


        # Salary by source
        salary_by_source = df[df['salary_numeric'].notna()].groupby('source')['salary_numeric'].agg(['mean', 'count']).round(0)

        # Save to gold layer
        self.save_analytics(salary_stats.T, "salary_statistics")
        self.save_analytics(salary_by_source, "salary_by_source")

        return salary_stats, salary_by_source

    def create_skills_demand(self, df):
        """Create analytics: Most demanded skills"""
        logger.info("Creating skills demand analytics...")

        # Extract individual skills
        all_skills = []
        for skills_str in df['skills_extracted'].dropna():
            if skills_str:
                skills = [s.strip() for s in skills_str.split(',') if s.strip()]
                all_skills.extend(skills)

        # Count skill frequencies
        from collections import Counter
        skill_counts = Counter(all_skills)
        skills_df = pd.DataFrame(list(skill_counts.items()), columns=['skill', 'count'])
        skills_df = skills_df.sort_values('count', ascending=False).head(30)

        # Save to gold layer
        self.save_analytics(skills_df, "top_skills")
        return skills_df

    def create_trends_analysis(self, df):
        """Create analytics: Job market trends"""
        logger.info("Creating trends analysis...")

        # Convert publication_date to datetime
        df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')

        # Jobs by date
        daily_stats = df.groupby(df['publication_date'].dt.date).size().reset_index(name='job_count')

        # Jobs by month
        monthly_stats = df.groupby(df['publication_date'].dt.to_period('M')).size().reset_index(name='job_count')
        monthly_stats['publication_date'] = monthly_stats['publication_date'].astype(str)

        # Save to gold layer
        self.save_analytics(daily_stats, "daily_job_trends")
        self.save_analytics(monthly_stats, "monthly_job_trends")

        return daily_stats, monthly_stats

    def create_contract_type_analysis(self, df):
        """Create analytics: Contract types distribution"""
        logger.info("Creating contract type analysis...")

        contract_stats = df.groupby('contract_type').size().reset_index(name='count')
        contract_stats = contract_stats.sort_values('count', ascending=False)

        # Save to gold layer
        self.save_analytics(contract_stats, "contract_types")
        return contract_stats

    def create_source_category_matrix(self, df):
        """Create analytics: Source vs Category matrix"""
        logger.info("Creating source-category matrix...")

        # Create pivot table
        categories_expanded = df['categories'].explode()
        matrix = pd.crosstab(df['source'], categories_expanded, margins=True)
        if 'All' in matrix.columns:
            matrix = matrix.sort_values('All', axis=0, ascending=False)
            matrix = matrix.sort_values('All', axis=1, ascending=False)


        # Save to gold layer
        self.save_analytics(matrix, "source_category_matrix")
        return matrix

    def generate_summary_report(self, df):
        """Generate comprehensive summary report"""
        logger.info("Generating summary report...")

        summary = {
            'total_jobs': len(df),
            'unique_companies': df['company'].nunique(),
            'unique_locations': df['location'].nunique(),
            'sources_count': df['source'].nunique(),
            'date_range': f"{df['publication_date'].min()} to {df['publication_date'].max()}",
            'top_skills_count': len(df['skills_extracted'].dropna()),
            'avg_description_length': df['description'].str.len().mean().round(0),
            'data_quality_score': 'High'  # Could be calculated
        }

        summary_df = pd.DataFrame(list(summary.items()), columns=['metric', 'value'])

        # Save to gold layer
        self.save_analytics(summary_df, "summary_report")
        return summary

    def save_analytics(self, df, filename):
        """Save analytics data to gold layer"""
        csv_path = self.gold_path / f"{filename}.csv"
        json_path = self.gold_path / f"{filename}.json"

        # Save CSV
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        # Save JSON
        df.to_json(json_path, orient='records', indent=2, date_format='iso', force_ascii=False)

        logger.info(f"Saved analytics: {filename} ({len(df)} records)")

    def generate_analytics(self):
        """Generate all analytics tables"""
        logger.info("Starting Gold layer analytics generation...")

        # Load silver data
        df = self.load_silver_data()
        if df.empty:
            logger.error("No data available for analytics")
            return 0

        analytics_generated = 0

        try:
            # Generate various analytics
            analytics_functions = [
                self.create_jobs_by_source,
                self.create_jobs_by_category,
                self.create_top_companies,
                self.create_location_analysis,
                self.create_salary_analysis,
                self.create_skills_demand,
                self.create_trends_analysis,
                self.create_contract_type_analysis,
                self.create_source_category_matrix,
                self.generate_summary_report
            ]

            for func in analytics_functions:
                try:
                    result = func(df)
                    analytics_generated += 1
                    print(f"✓ Generated {func.__name__.replace('create_', '').replace('generate_', '')} analytics")
                except Exception as e:
                    logger.error(f"Error in {func.__name__}: {str(e)}")
                    print(f"✗ Error in {func.__name__}: {str(e)}")

            logger.info(f"Gold layer analytics complete: {analytics_generated} tables generated")
            return analytics_generated

        except Exception as e:
            logger.error(f"Error in analytics generation: {str(e)}")
            return 0

if __name__ == "__main__":
    gold = GoldLayer()
    gold.generate_analytics()
