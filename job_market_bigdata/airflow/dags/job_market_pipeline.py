#!/usr/bin/env python3
"""
Airflow DAG for Job Market Big Data Pipeline
Orchestrates the complete ETL pipeline: Scraping → Cleaning → Analytics → SQL Loading
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.dates import days_ago
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import pipeline functions
from scraping.indeed_scraper import scrape_indeed
from scraping.linkedin_scraper import scrape_linkedin
from scraping.rekrute_scraper import scrape_rekrute
from scraping.emploi_ma_scraper import scrape_emploi_ma
from transformation.silver_transformation import SilverLayer
from transformation.gold_transformation import GoldLayer
from warehouse.load_sqlserver import load_to_sqlserver
from ingestion.producer import JobMarketProducer

# Default DAG arguments
default_args = {
    'owner': 'job_market_team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

# Create DAG
dag = DAG(
    'job_market_bigdata_pipeline',
    default_args=default_args,
    description='Complete ETL pipeline for job market analytics',
    schedule_interval='@daily',  # Run daily
    max_active_runs=1,
    tags=['job_market', 'bigdata', 'etl'],
)

def scrape_indeed_task():
    """Airflow task for Indeed scraping"""
    return scrape_indeed()

def scrape_linkedin_task():
    """Airflow task for LinkedIn scraping"""
    return scrape_linkedin()

def scrape_rekrute_task():
    """Airflow task for Rekrute scraping"""
    return scrape_rekrute()

def scrape_emploi_ma_task():
    """Airflow task for Emploi.ma scraping"""
    return scrape_emploi_ma()

def silver_transformation_task():
    """Airflow task for silver layer transformation"""
    silver = SilverLayer()
    return silver.process_all_sources()

def gold_analytics_task():
    """Airflow task for gold layer analytics"""
    gold = GoldLayer()
    return gold.generate_analytics()

def sql_server_loading_task():
    """Airflow task for SQL Server data loading"""
    return load_to_sqlserver()

def kafka_streaming_task():
    """Airflow task for Kafka streaming"""
    producer = JobMarketProducer()
    if producer.connect():
        try:
            return producer.load_and_send_silver_data()
        finally:
            producer.close()
    else:
        raise Exception("Failed to connect to Kafka")

def data_quality_check():
    """Check data quality and send alerts if needed"""
    from utils.data_quality import validate_data_completeness

    # Load silver data
    silver_path = project_root / "data" / "silver" / "all_sources_cleaned.csv"
    if silver_path.exists():
        df = pd.read_csv(silver_path, encoding='utf-8-sig')
        completeness = validate_data_completeness(df)

        # Check if data quality is acceptable (>80% complete)
        avg_completeness = sum(completeness.values()) / len(completeness)
        if avg_completeness < 80:
            raise Exception(f"Data quality too low: {avg_completeness:.1f}% complete")

        return f"Data quality check passed: {avg_completeness:.1f}% complete"
    else:
        raise Exception("Silver data not found for quality check")

# Task definitions
scrape_indeed_op = PythonOperator(
    task_id='scrape_indeed',
    python_callable=scrape_indeed_task,
    dag=dag,
)

scrape_linkedin_op = PythonOperator(
    task_id='scrape_linkedin',
    python_callable=scrape_linkedin_task,
    dag=dag,
)

scrape_rekrute_op = PythonOperator(
    task_id='scrape_rekrute',
    python_callable=scrape_rekrute_task,
    dag=dag,
)

scrape_emploi_ma_op = PythonOperator(
    task_id='scrape_emploi_ma',
    python_callable=scrape_emploi_ma_task,
    dag=dag,
)

silver_transform_op = PythonOperator(
    task_id='silver_transformation',
    python_callable=silver_transformation_task,
    dag=dag,
)

data_quality_op = PythonOperator(
    task_id='data_quality_check',
    python_callable=data_quality_check,
    dag=dag,
)

gold_analytics_op = PythonOperator(
    task_id='gold_analytics',
    python_callable=gold_analytics_task,
    dag=dag,
)

sql_loading_op = PythonOperator(
    task_id='sql_server_loading',
    python_callable=sql_server_loading_task,
    dag=dag,
)

kafka_streaming_op = PythonOperator(
    task_id='kafka_streaming',
    python_callable=kafka_streaming_task,
    dag=dag,
)

# Notification task (optional - requires email setup)
notification_op = BashOperator(
    task_id='pipeline_complete_notification',
    bash_command='echo "Job Market Big Data Pipeline completed successfully at $(date)"',
    dag=dag,
)

# Task dependencies
# Scraping tasks run in parallel
[scrape_indeed_op, scrape_linkedin_op, scrape_rekrute_op, scrape_emploi_ma_op] >> silver_transform_op

# Silver transformation → Quality check → Gold analytics
silver_transform_op >> data_quality_op >> gold_analytics_op

# Gold analytics → SQL loading and Kafka streaming (parallel)
gold_analytics_op >> [sql_loading_op, kafka_streaming_op]

# Final notification
[sql_loading_op, kafka_streaming_op] >> notification_op

if __name__ == "__main__":
    print("Job Market Big Data Pipeline DAG")
    print("This DAG orchestrates:")
    print("1. Web scraping from 4 job platforms")
    print("2. Data cleaning and NLP processing")
    print("3. Analytics and KPI generation")
    print("4. SQL Server data warehouse loading")
    print("5. Kafka real-time streaming")
    print("\nTo run this DAG:")
    print("1. Start Airflow: airflow scheduler & airflow webserver")
    print("2. Enable the DAG in Airflow UI")
    print("3. Trigger manually or wait for scheduled run")