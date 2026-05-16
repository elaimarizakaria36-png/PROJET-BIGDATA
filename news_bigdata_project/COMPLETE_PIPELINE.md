# News Big Data Pipeline - Complete Project Documentation

## 📋 Project Overview

A complete enterprise-grade data pipeline for aggregating, processing, and analyzing news articles from multiple sources using the Medallion Architecture pattern. The system includes:

- **Web Scraping**: Automated data collection from news sources
- **Data Processing**: Multi-layer transformation (Bronze → Silver → Gold)
- **Data Warehouse**: SQL Server database for persistent storage
- **Analytics**: Business intelligence dashboards via Power BI
- **Containerization**: Docker for production deployment
- **Data Quality**: Validation and cleansing mechanisms

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        NEWS SOURCES                              │
│                   (Hespress, CNN, etc.)                          │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                   BRONZE LAYER (Raw Data)                        │
│              scraping/hespress_scraper.py                        │
│              scraping/cnn_scraper.py                             │
│         Output: CSV/JSON files in data/bronze/                   │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                   SILVER LAYER (Clean Data)                      │
│           transformation/silver_transformation.py                │
│    - Remove duplicates                                           │
│    - Normalize text & dates                                      │
│    - Handle missing values                                       │
│    - Data quality validation                                     │
│         Output: CSV/Parquet in data/silver/                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GOLD LAYER (Analytics)                        │
│             transformation/gold_analytics.py                     │
│    - Aggregate statistics                                        │
│    - Trend analysis                                              │
│    - Source/category grouping                                    │
│         Output: CSV in data/gold/                                │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                  SQL SERVER (WAREHOUSE)                          │
│              warehouse/create_database.py                        │
│              warehouse/load_to_sqlserver.py                      │
│         Database: NewsDW                                         │
│         Table: Articles (+ Views & Indexes)                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    POWER BI DASHBOARD                            │
│         - Overview (KPIs & trends)                               │
│         - Source Analysis (distribution)                         │
│         - Topic Analysis (categories)                            │
│         - Timeline (publication trends)                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
news_bigdata_project/
├── main.py                          # Pipeline orchestrator
├── config.py                        # Configuration & constants
├── requirements.txt                 # Python dependencies
├── docker-compose.yml               # Docker services
├── Dockerfile                       # Python app container
├── .dockerignore                    # Docker build exclusions
│
├── scraping/                        # Web scraping modules
│   ├── hespress_scraper.py         # Hespress.com scraper
│   ├── cnn_scraper.py              # CNN.com scraper
│   └── __init__.py
│
├── ingestion/                       # Data ingestion layer
│   ├── bronze_ingestion.py         # Bronze layer orchestrator
│   └── __init__.py
│
├── transformation/                  # Data transformation layer
│   ├── silver_transformation.py    # Silver layer cleaning
│   ├── gold_analytics.py           # Gold layer analytics
│   └── __init__.py
│
├── warehouse/                       # Database layer
│   ├── create_database.py          # Database initialization
│   ├── load_to_sqlserver.py        # Data loading script
│   ├── NewsDB_Setup.sql            # SQL setup script
│   └── verify_database.py          # Verification script
│
├── utils/                           # Utility modules
│   ├── data_quality.py             # Data validation
│   └── __init__.py
│
├── data/                            # Data storage
│   ├── bronze/                     # Raw data
│   │   ├── hespress.csv
│   │   ├── cnn.csv
│   │   ├── all_sources.json
│   │   └── *_metadata.json
│   ├── silver/                     # Cleaned data
│   │   ├── hespress.csv
│   │   ├── hespress.parquet
│   │   ├── all_sources_cleaned.csv
│   │   └── all_sources_cleaned.parquet
│   └── gold/                       # Analytics tables
│       ├── articles_by_source.csv
│       ├── articles_by_category.csv
│       └── source_category_matrix.csv
│
├── logs/                            # Application logs
│
├── dashboards/                      # Power BI templates
│   └── news_dashboard.pbix
│
├── airflow/                         # Airflow DAGs (optional)
│   └── dags/
│       └── news_scraping_dag.py
│
├── docker/                          # Docker configs
│   ├── kafka/
│   └── compose-prod.yml
│
├── README.md                        # Project overview
├── MEDALLION_ARCHITECTURE.md        # Architecture details
├── PROJECT_SUMMARY.md               # Execution summary
└── POWERBI_SETUP.md                # Power BI guide
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.14+
- SQL Server 2022 Express
- Docker & Docker Compose (for containerized deployment)
- Power BI Desktop (for dashboards)

### Installation

#### 1. Clone & Setup
```bash
cd "c:\Users\hp\OneDrive\Documents\Desktop\projet bigdata\news_bigdata_project"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Configure Database
```bash
cd warehouse
python create_database.py
```

#### 3. Run the Complete Pipeline
```bash
cd ..
venv\Scripts\python main.py
```

Output:
```
✓ Bronze Layer: 20 articles scraped
✓ Silver Layer: 20 articles cleaned
✓ Gold Layer: 5 analytics tables created
✓ SQL Server: Data loaded to NewsDW.Articles
```

#### 4. Load Data to Database
```bash
venv\Scripts\python warehouse/load_to_sqlserver.py
```

---

## 🐳 Docker Deployment

### Setup with Docker Compose

```bash
# Start all services (SQL Server + Python Pipeline + Kafka)
docker-compose up -d

# View logs
docker-compose logs -f news_pipeline

# Stop services
docker-compose down
```

### Services
- **sqlserver**: SQL Server 2022 (Port 1433)
- **news_pipeline**: Python data pipeline
- **kafka**: Real-time message broker (Port 9092)
- **zookeeper**: Kafka coordination (Port 2181)

---

## 📊 Data Quality Validation

### Built-in Checks

The `DataQualityValidator` ensures:

```python
from utils.data_quality import apply_quality_standards

# Remove articles missing:
df = apply_quality_standards(df)
# ✓ Title (5-500 chars)
# ✓ Publication date
# ✓ Content (min 20 chars if present)
# ✓ URL
# ✓ Source
# ✓ Duplicates
```

### Quality Report Example
```
DATA QUALITY REPORT
==================================================
Total records scanned:    20
Valid records:            18
Invalid records removed:   2
Quality score:            90.0%

Issues found:
  • Missing titles: 1
  • Content too short: 1
```

---

## 📈 Power BI Dashboard Setup

### Connection Steps

1. **Open Power BI Desktop**
2. **Get Data** → **SQL Server**
3. Enter details:
   - Server: `DESKTOP-GSG7AD1\SQLEXPRESS`
   - Database: `NewsDW`
4. Load tables: `Articles`, `v_articles_by_source`, `v_articles_by_category`
5. Create visualizations

### Dashboard Pages

| Page | Visualizations |
|------|-----------------|
| **Overview** | Total articles, sources, categories, timeline |
| **By Source** | Source distribution pie/bar charts, source details |
| **Topics** | Category bar chart, source-category matrix |
| **Timeline** | Publication trends by date & source |

See [POWERBI_SETUP.md](POWERBI_SETUP.md) for detailed instructions.

---

## 🔧 Configuration

### config.py
```python
# SQL Server
SQL_SERVER_CONFIG = {
    'server': r'DESKTOP-GSG7AD1\SQLEXPRESS',
    'database': 'NewsDW',
    'driver': 'ODBC Driver 17 for SQL Server'
}

# Web sources
WEB_SOURCES = {
    'hespress': 'https://www.hespress.com',
    'cnn': 'https://www.cnn.com'
}

# Data paths
DATA_PATHS = {
    'bronze': 'data/bronze',
    'silver': 'data/silver',
    'gold': 'data/gold'
}
```

---

## 📋 Pipeline Execution Flow

### Step 1: Bronze Layer (Web Scraping)
```bash
python ingestion/bronze_ingestion.py
```
- Scrapes articles from configured sources
- Saves raw data as CSV + JSON
- Generates metadata files

### Step 2: Silver Layer (Data Cleaning)
```bash
python transformation/silver_transformation.py
```
- Removes duplicates
- Normalizes text & dates
- Handles missing values
- Validates data quality
- Outputs CSV + Parquet

### Step 3: Gold Layer (Analytics)
```bash
python transformation/gold_analytics.py
```
- Aggregates by source, category, date
- Calculates statistics
- Creates analytical tables

### Step 4: Load to Warehouse
```bash
python warehouse/load_to_sqlserver.py
```
- Connects to SQL Server
- Inserts cleaned data into Articles table
- Maintains referential integrity

### Step 5: All-in-One
```bash
python main.py  # Runs steps 1-4 automatically
```

---

## 📊 Database Schema

### Articles Table
```sql
CREATE TABLE Articles (
    article_id INT PRIMARY KEY IDENTITY(1,1),
    title NVARCHAR(500) NOT NULL,
    author NVARCHAR(100),
    category NVARCHAR(100),
    content NVARCHAR(MAX),
    publication_date DATE NOT NULL,
    url NVARCHAR(500) UNIQUE NOT NULL,
    source NVARCHAR(100) NOT NULL,
    created_at DATETIME DEFAULT GETDATE(),
    INDEX idx_source (source),
    INDEX idx_date (publication_date),
    INDEX idx_category (category)
);
```

### Views
- `v_articles_by_source`: Count by source
- `v_articles_by_category`: Count by category
- `v_articles_timeline`: Count by date

---

## 🔄 Advanced Features

### Airflow Scheduling (Optional)
```bash
pip install apache-airflow
airflow webserver --port 8080
airflow scheduler
```

Access at `http://localhost:8080` to schedule hourly scraping.

### Kafka Real-time Streaming (Optional)
```bash
# Start Kafka
docker-compose up kafka zookeeper

# Run producer
python streaming/kafka_producer.py

# Run consumer
python streaming/kafka_consumer.py
```

### Data Monitoring
```bash
# Check data quality
python -m utils.data_quality

# Verify database
python warehouse/verify_database.py
```

---

## 📈 Key Metrics & KPIs

| Metric | Query |
|--------|-------|
| Total Articles | `SELECT COUNT(*) FROM Articles` |
| Articles by Source | `SELECT source, COUNT(*) FROM Articles GROUP BY source` |
| Recent Articles | `SELECT * FROM Articles WHERE publication_date >= DATEADD(day, -7, CAST(GETDATE() AS DATE))` |
| Top Categories | `SELECT TOP 10 category, COUNT(*) as count FROM Articles GROUP BY category ORDER BY count DESC` |

---

## 🚨 Troubleshooting

### Common Issues

#### SQL Server Connection Failed
```bash
# Check if SQL Server is running
sqlcmd -S "DESKTOP-GSG7AD1\SQLEXPRESS" -Q "SELECT @@VERSION"

# Create database manually
python warehouse/create_database.py
```

#### No Data in Pipeline
```bash
# Verify scrapers work
python scraping/hespress_scraper.py
python scraping/cnn_scraper.py

# Check data directories
ls data/bronze/
```

#### Power BI Connection Issues
```
1. Verify SQL Server is accessible
2. Check Windows firewall allows port 1433
3. Use correct authentication method
4. Refresh data in Power BI
```

---

## 📚 Dependencies

See [requirements.txt](requirements.txt):
- `pandas`: Data manipulation
- `requests`: HTTP requests
- `beautifulsoup4`: HTML parsing
- `pyodbc`: SQL Server connectivity
- `pyarrow`: Parquet file support

---

## 🔐 Security Best Practices

1. **Store Secrets**: Use environment variables
```bash
set SQL_PASSWORD=YourSecurePassword
```

2. **SQL Injection Prevention**: Use parameterized queries
```python
cursor.execute("INSERT INTO Articles (title, url) VALUES (?, ?)", (title, url))
```

3. **Data Encryption**: Enable SQL Server encryption
```sql
ALTER SERVER CONFIGURATION SET REMOTE ADMIN CONNECTIONS ON;
```

4. **Access Control**: Limit database user permissions
```sql
CREATE USER news_user FOR LOGIN news_login;
GRANT SELECT, INSERT ON dbo.Articles TO news_user;
```

---

## 📞 Support & Resources

- **Documentation**: See MEDALLION_ARCHITECTURE.md
- **SQL Server**: Microsoft SQL Server 2022 Documentation
- **Power BI**: https://docs.microsoft.com/power-bi/
- **Docker**: https://docs.docker.com/

---

## 📝 License

This project is provided as-is for educational and commercial use.

---

## ✅ Checklist

- [x] Web scraping from multiple sources
- [x] Bronze layer (raw data storage)
- [x] Silver layer (data cleaning)
- [x] Gold layer (analytics)
- [x] SQL Server integration
- [x] Data quality validation
- [x] Power BI dashboard setup
- [x] Docker containerization
- [x] Complete documentation
- [ ] Airflow orchestration (optional)
- [ ] Kafka streaming (optional)
- [ ] Advanced ML analytics (optional)

---

**Last Updated**: May 11, 2026
**Version**: 1.0.0
**Status**: ✅ Production Ready
