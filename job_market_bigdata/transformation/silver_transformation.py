#!/usr/bin/env python3
"""
Silver Layer Transformation
Data cleaning, normalization, and NLP processing
"""

import pandas as pd
import numpy as np
import logging
import re
from datetime import datetime
from pathlib import Path

# Allow running this module directly (e.g., `python transformation/silver_transformation.py`) 
# by ensuring `job_market_bigdata` package root is on sys.path.
import sys
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from utils.nlp_utils import clean_html, detect_language, extract_top_keywords
from utils.data_quality import validate_job_data


logger = logging.getLogger(__name__)

class SilverLayer:
    """Silver layer data processing and cleaning"""

    def __init__(self):
        self.bronze_path = Path(__file__).parent.parent / "data" / "bronze"
        self.silver_path = Path(__file__).parent.parent / "data" / "silver"
        self.silver_path.mkdir(parents=True, exist_ok=True)

    def load_bronze_data(self):
        """Load all bronze data files"""
        all_data = []

        # Load data from all sources
        sources = ['indeed', 'linkedin', 'rekrute', 'emploi_ma']

        for source in sources:
            csv_file = self.bronze_path / f"{source}_jobs.csv"
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8-sig')
                    df['source_file'] = source
                    all_data.append(df)
                    logger.info(f"Loaded {len(df)} records from {source}")
                except Exception as e:
                    logger.error(f"Error loading {csv_file}: {str(e)}")

        if not all_data:
            logger.warning("No bronze data files found")
            return pd.DataFrame()

        # Combine all data
        combined_df = pd.concat(all_data, ignore_index=True)
        logger.info(f"Total records loaded: {len(combined_df)}")
        return combined_df

    def clean_text_data(self, df):
        """Clean and normalize text data"""
        logger.info("Cleaning text data...")

        # Clean HTML from descriptions
        df['description'] = df['description'].fillna('').apply(clean_html)

        # Normalize text fields
        text_columns = ['title', 'company', 'location', 'skills']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].fillna('').str.strip()

        # Standardize location names
        location_mapping = {
            'casablanca': 'Casablanca',
            'rabat': 'Rabat',
            'marrakech': 'Marrakech',
            'fes': 'Fès',
            'agadir': 'Agadir',
            'tanger': 'Tanger',
            'meknes': 'Meknès',
            'oujda': 'Oujda',
            'remote': 'Remote',
            'télétravail': 'Remote'
        }

        df['location'] = df['location'].str.lower().replace(location_mapping)

        # Clean salary data
        df['salary'] = df['salary'].fillna('').str.strip()
        df['salary'] = df['salary'].str.replace(r'[^\d€$MAD\s-]', '', regex=True)

        # Standardize contract types
        contract_mapping = {
            'cdi': 'CDI',
            'cdd': 'CDD',
            'stage': 'Stage',
            'internship': 'Stage',
            'freelance': 'Freelance',
            'contract': 'CDD'
        }

        df['contract_type'] = df['contract_type'].fillna('CDI').str.lower().replace(contract_mapping)

        return df

    def add_nlp_features(self, df):
        """Add NLP features to the data"""
        logger.info("Adding NLP features...")

        # Detect language
        df['language'] = df['description'].apply(detect_language)

        # Extract keywords
        df['top_keywords'] = df['description'].apply(extract_top_keywords)

        # Enhanced skills extraction
        df['skills_extracted'] = df.apply(self.extract_skills_enhanced, axis=1)

        return df

    def extract_skills_enhanced(self, row):
        """Enhanced skills extraction from title, description, and existing skills"""
        text = f"{row.get('title', '')} {row.get('description', '')} {row.get('skills', '')}"

        # Skills keywords with categories
        skills_dict = {
            'Programming Languages': ['python', 'java', 'javascript', 'c++', 'c#', 'r', 'scala', 'php', 'ruby', 'go', 'rust'],
            'Data Science': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras', 'jupyter', 'matplotlib', 'seaborn'],
            'Big Data': ['spark', 'hadoop', 'kafka', 'airflow', 'flink', 'storm'],
            'Databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'cassandra', 'redis', 'elasticsearch'],
            'Cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform'],
            'BI Tools': ['power bi', 'tableau', 'qlik', 'looker', 'excel'],
            'DevOps': ['jenkins', 'git', 'github', 'gitlab', 'linux', 'bash'],
            'AI/ML': ['machine learning', 'deep learning', 'ai', 'nlp', 'computer vision']
        }

        found_skills = []
        text_lower = text.lower()

        for category, skills in skills_dict.items():
            for skill in skills:
                if skill in text_lower:
                    found_skills.append(f"{category}: {skill.title()}")

        return ', '.join(found_skills)

    def remove_duplicates(self, df):
        """Remove duplicate job offers"""
        logger.info(f"Removing duplicates from {len(df)} records...")

        # Define columns to check for duplicates
        duplicate_cols = ['title', 'company', 'location', 'source']

        # Remove exact duplicates
        df_clean = df.drop_duplicates(subset=duplicate_cols, keep='first')

        duplicates_removed = len(df) - len(df_clean)
        logger.info(f"Removed {duplicates_removed} duplicate records")

        return df_clean

    def validate_data_quality(self, df):
        """Apply data quality validation"""
        logger.info("Applying data quality validation...")

        # Use the data quality validation function
        valid_df, quality_report = validate_job_data(df)

        logger.info(f"Quality validation: {len(valid_df)}/{len(df)} records passed")
        logger.info(f"Quality score: {quality_report.get('quality_score', 0):.1f}%")

        return valid_df

    def add_metadata(self, df):
        """Add processing metadata"""
        df['processed_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        df['data_quality_score'] = 'High'  # Could be calculated based on completeness

        return df

    def save_silver_data(self, df, filename):
        """Save cleaned data to silver layer"""
        csv_path = self.silver_path / f"{filename}.csv"
        parquet_path = self.silver_path / f"{filename}.parquet"
        json_path = self.silver_path / f"{filename}.json"

        # Ensure expected columns exist for downstream layers / SQL loading.
        df = df.copy()
        for col, default in [
            ('skills', ''),
            ('skills_extracted', ''),
            ('top_keywords', ''),
            ('language', 'unknown'),
            ('description', ''),
            ('url', ''),
            ('processed_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')), 
            ('data_quality_score', 'High'),
        ]:
            if col not in df.columns:
                df[col] = default

        # Save CSV
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')


        # Save Parquet for efficient storage
        try:
            df.to_parquet(parquet_path, index=False)
        except ImportError:
            logger.warning("PyArrow not available, skipping Parquet save")

        # Save JSON
        df.to_json(json_path, orient='records', indent=2, date_format='iso', force_ascii=False)

        logger.info(f"Saved {len(df)} records to silver layer: {filename}")

    def process_source_data(self, source_name):
        """Process data for a specific source"""
        logger.info(f"Processing {source_name} data...")

        csv_file = self.bronze_path / f"{source_name}_jobs.csv"
        if not csv_file.exists():
            logger.warning(f"Source file not found: {csv_file}")
            return 0

        # Load data
        df = pd.read_csv(csv_file, encoding='utf-8-sig')

        # Clean data
        df = self.clean_text_data(df)

        # Add NLP features
        df = self.add_nlp_features(df)

        # Remove duplicates
        df = self.remove_duplicates(df)

        # Validate data quality
        df = self.validate_data_quality(df)

        # Add metadata
        df = self.add_metadata(df)

        # Save processed data
        self.save_silver_data(df, f"{source_name}_clean")

        return len(df)

    def combine_all_sources(self):
        """Combine all cleaned source data into one dataset"""
        logger.info("Combining all source data...")

        all_clean_data = []
        sources = ['indeed', 'linkedin', 'rekrute', 'emploi_ma']

        for source in sources:
            csv_file = self.silver_path / f"{source}_clean.csv"
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8-sig')
                    all_clean_data.append(df)
                    logger.info(f"Loaded {len(df)} cleaned records from {source}")
                except Exception as e:
                    logger.error(f"Error loading {csv_file}: {str(e)}")

        if not all_clean_data:
            logger.warning("No cleaned data files found")
            return 0

        # Combine all data
        combined_df = pd.concat(all_clean_data, ignore_index=True)

        # Final deduplication across all sources
        combined_df = self.remove_duplicates(combined_df)

        # Save combined dataset
        self.save_silver_data(combined_df, "all_sources_cleaned")

        logger.info(f"Combined dataset: {len(combined_df)} total records")
        return len(combined_df)

    def process_all_sources(self):
        """Process all sources and combine data"""
        logger.info("Starting Silver layer processing...")

        total_processed = 0

        # Process each source
        sources = ['indeed', 'linkedin', 'rekrute', 'emploi_ma']
        for source in sources:
            try:
                count = self.process_source_data(source)
                total_processed += count
                print(f"✓ Processed {count} {source} jobs")
            except Exception as e:
                logger.error(f"Error processing {source}: {str(e)}")
                print(f"✗ Error processing {source}: {str(e)}")

        # Combine all sources
        try:
            combined_count = self.combine_all_sources()
            print(f"✓ Combined {combined_count} jobs from all sources")
        except Exception as e:
            logger.error(f"Error combining sources: {str(e)}")
            print(f"✗ Error combining sources: {str(e)}")

        logger.info(f"Silver layer processing complete: {total_processed} records processed")
        return total_processed

if __name__ == "__main__":
    silver = SilverLayer()
    silver.process_all_sources()