"""
Project Configuration File
Contains paths and settings for the news big data pipeline
"""

import os
from datetime import datetime

# ===========================
# PATHS CONFIGURATION
# ===========================

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Data Lake Paths
DATA_BRONZE_PATH = os.path.join(PROJECT_ROOT, 'data', 'bronze')
DATA_SILVER_PATH = os.path.join(PROJECT_ROOT, 'data', 'silver')
DATA_GOLD_PATH = os.path.join(PROJECT_ROOT, 'data', 'gold')

# Module Paths
SCRAPING_PATH = os.path.join(PROJECT_ROOT, 'scraping')
INGESTION_PATH = os.path.join(PROJECT_ROOT, 'ingestion')
TRANSFORMATION_PATH = os.path.join(PROJECT_ROOT, 'transformation')
WAREHOUSE_PATH = os.path.join(PROJECT_ROOT, 'warehouse')
AIRFLOW_PATH = os.path.join(PROJECT_ROOT, 'airflow')
DOCKER_PATH = os.path.join(PROJECT_ROOT, 'docker')

# ===========================
# DATABASE CONFIGURATION
# ===========================

# SQL Server Connection
SQL_SERVER_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': 'DESKTOP-GSG7AD1\\SQLEXPRESS',
    'database': 'NewsDB',
    'trusted_connection': 'yes'
}

# ===========================
# SCRAPER CONFIGURATION
# ===========================

# Web Sources to Scrape
WEB_SOURCES = {
    'hespress': {
        'url': 'https://www.hespress.com',
        'enabled': True,
        'timeout': 10
    },
    'cnn': {
        'url': 'https://www.cnn.com',
        'enabled': True,
        'timeout': 10
    }
}

# Request Headers
REQUEST_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# ===========================
# FILE FORMAT CONFIGURATION
# ===========================

# Formats for each layer
FILE_FORMATS = {
    'bronze': ['csv', 'json'],      # Raw data: CSV and JSON
    'silver': ['csv', 'parquet'],   # Cleaned: CSV and Parquet
    'gold': ['csv', 'parquet']      # Analytics: CSV and Parquet
}

# CSV Encoding
CSV_ENCODING = 'utf-8'

# ===========================
# DATA PROCESSING CONFIGURATION
# ===========================

# Pandas settings
PANDAS_CONFIG = {
    'display_max_columns': None,
    'display_max_rows': 100,
    'display_width': None
}

# Date Format (ISO 8601)
DATE_FORMAT = '%Y-%m-%d'

# Metadata Configuration
INCLUDE_METADATA = True
METADATA_FIELDS = ['source', 'timestamp', 'record_count', 'columns', 'date_range']

# ===========================
# LOGGING CONFIGURATION
# ===========================

LOG_LEVEL = 'INFO'
LOG_FORMAT = '[%(levelname)s] %(asctime)s - %(name)s: %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# ===========================
# PIPELINE CONFIGURATION
# ===========================

# Execute all layers in sequence
PIPELINE_SEQUENCE = ['bronze', 'silver', 'gold']

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

# Timeout
REQUEST_TIMEOUT = 10  # seconds

# ===========================
# AIRFLOW CONFIGURATION (Optional)
# ===========================

AIRFLOW_CONFIG = {
    'dag_id': 'news_pipeline',
    'owner': 'data_engineer',
    'schedule_interval': '0 0 * * *',  # Daily at midnight
    'catchup': False,
    'email_on_failure': False,
    'email_on_retry': False
}

# ===========================
# KAFKA CONFIGURATION (Optional)
# ===========================

KAFKA_CONFIG = {
    'bootstrap_servers': 'localhost:9092',
    'topic': 'news_articles',
    'group_id': 'news_pipeline_group',
    'auto_offset_reset': 'earliest'
}

# ===========================
# UTILITY FUNCTIONS
# ===========================

def get_timestamp():
    """Get current timestamp in YYYYMMDD_HHMMSS format"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def ensure_directories_exist():
    """Create necessary directories if they don't exist"""
    paths = [DATA_BRONZE_PATH, DATA_SILVER_PATH, DATA_GOLD_PATH]
    for path in paths:
        os.makedirs(path, exist_ok=True)

def get_sql_connection_string():
    """Build SQL Server connection string"""
    config = SQL_SERVER_CONFIG
    return f"Driver={config['driver']};Server={config['server']};Database={config['database']};Trusted_Connection={config['trusted_connection']};"

# Initialize on module import
ensure_directories_exist()

# ===========================
# VALIDATION
# ===========================

if __name__ == "__main__":
    print("Configuration Validation:")
    print(f"✓ Project Root: {PROJECT_ROOT}")
    print(f"✓ Data Paths: Bronze={DATA_BRONZE_PATH}")
    print(f"✓ SQL Server: {SQL_SERVER_CONFIG['server']}")
    print(f"✓ Web Sources: {list(WEB_SOURCES.keys())}")
    print(f"✓ All directories exist")
