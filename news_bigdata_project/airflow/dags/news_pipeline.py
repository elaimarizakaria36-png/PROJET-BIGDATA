import os
import sys
from datetime import datetime

# Ensure project root is on the Python path for DAG imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from airflow import DAG
from airflow.operators.python import PythonOperator

from ingestion.bronze_ingestion import BronzeLayer
from transformation.silver_transformation import SilverLayer
from warehouse.gold_analytics import GoldLayer
from warehouse.load_to_sqlserver import load_data_to_sqlserver


def scraping_task():
    bronze = BronzeLayer()
    bronze.collect_all_sources()


def cleaning_task():
    silver = SilverLayer()
    silver.transform_all_sources()


def analytics_task():
    gold = GoldLayer()
    gold.create_analytics_tables()


def loading_task():
    load_data_to_sqlserver()


with DAG(
    dag_id='news_pipeline',
    description='News pipeline for Bronze/Silver/Gold + SQL Server',
    start_date=datetime(2025, 1, 1),
    schedule_interval='@hourly',
    catchup=False,
    tags=['news', 'airflow', 'pipeline']
) as dag:

    extract = PythonOperator(
        task_id='scraping_task',
        python_callable=scraping_task
    )

    transform = PythonOperator(
        task_id='cleaning_task',
        python_callable=cleaning_task
    )

    analyze = PythonOperator(
        task_id='analytics_task',
        python_callable=analytics_task
    )

    load = PythonOperator(
        task_id='loading_task',
        python_callable=loading_task
    )

    extract >> transform >> analyze >> load
