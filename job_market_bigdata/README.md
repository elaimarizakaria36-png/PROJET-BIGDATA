# Job Market Big Data Analytics Platform

A comprehensive Big Data platform for collecting, processing, and analyzing IT & AI job market data from multiple sources using modern data engineering practices.

## 🏗️ Architecture Overview

This platform implements a **Medallion Architecture** with the following layers:

### 🥉 Bronze Layer (Raw Data)
- Web scraping from 4 job platforms: Indeed, LinkedIn, Rekrute, Emploi.ma
- Raw data storage in CSV format
- Minimal processing, maximum fidelity

### 🥈 Silver Layer (Cleaned Data)
- Data cleaning and normalization
- NLP processing for skills extraction
- Language detection and text quality validation
- Deduplication and standardization

### 🥇 Gold Layer (Analytics)
- KPI generation and business metrics
- Skills demand analysis
- Salary comparisons and market trends
- Company and location insights

### 🚀 Additional Components
- **Real-time Streaming**: Kafka integration for live data processing
- **Orchestration**: Apache Airflow for scheduled pipeline execution
- **Data Warehouse**: SQL Server for structured data storage
- **Visualization**: Streamlit dashboard and Power BI templates
- **Containerization**: Docker for easy deployment

## 📋 Features

### Data Collection
- ✅ Multi-platform scraping (Indeed, LinkedIn, Rekrute, Emploi.ma)
- ✅ Intelligent job detail extraction
- ✅ Skills detection and categorization
- ✅ Rate limiting and error handling
- ✅ Resume capability for interrupted scrapes

### Data Processing
- ✅ Text cleaning and normalization
- ✅ NLP-powered skills extraction
- ✅ Language detection
- ✅ Data quality validation
- ✅ Duplicate detection and removal

### Analytics & Insights
- ✅ Skills demand analysis
- ✅ Salary range comparisons
- ✅ Company hiring trends
- ✅ Location-based insights
- ✅ Temporal trend analysis

### Infrastructure
- ✅ Docker containerization
- ✅ SQL Server data warehouse
- ✅ Kafka streaming pipeline
- ✅ Airflow orchestration
- ✅ Comprehensive logging

### Visualization
- ✅ Interactive Streamlit dashboard
- ✅ Power BI template with pre-built queries
- ✅ Real-time metrics and KPIs
- ✅ Customizable charts and filters

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for local development)
- 8GB+ RAM recommended
- Windows/Linux/Mac

### 1. Clone and Setup
```bash
git clone <repository-url>
cd job-market-bigdata
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit database passwords and other settings
nano .env
```

### 3. Launch with Docker
```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Run Data Pipeline
```bash
# Execute complete pipeline
docker-compose exec job_market_app python main.py

# Or run specific components
docker-compose exec job_market_app python -c "from scraping.indeed_scraper import scrape_indeed; scrape_indeed()"
```

### 5. Access Dashboards
- **Streamlit Dashboard**: http://localhost:8501
- **Airflow UI**: http://localhost:8080 (admin/admin)
- **SQL Server**: localhost:1433 (sa/YourStrong!Passw0rd2024!)

## 📁 Project Structure

```
job_market_bigdata/
├── main.py                          # Main orchestration script
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Main application container
├── Dockerfile.dashboard            # Dashboard container
├── docker-compose.yml              # Multi-service orchestration
├── airflow/
│   └── dags/
│       └── job_market_pipeline.py  # Airflow DAG definition
├── scraping/                       # Web scraping modules
│   ├── indeed_scraper.py
│   ├── linkedin_scraper.py
│   ├── rekrute_scraper.py
│   └── emploi_ma_scraper.py
├── transformation/                 # Data processing layers
│   ├── silver_transformation.py
│   └── gold_transformation.py
├── warehouse/                      # Data warehouse loading
│   └── load_sqlserver.py
├── ingestion/                      # Streaming components
│   ├── producer.py
│   └── consumer.py
├── utils/                          # Utility functions
│   ├── nlp_utils.py
│   ├── data_quality.py
│   └── helpers.py
├── dashboards/                     # Visualization templates
│   ├── job_market_dashboard.py
│   ├── powerbi_template.m
│   └── README.md
├── docker/
│   └── init-db.sql                # Database initialization
├── data/                          # Data storage (created at runtime)
│   ├── bronze/
│   ├── silver/
│   └── gold/
└── logs/                          # Application logs
```

## 🔧 Configuration

### Environment Variables
```bash
# Database Configuration
SQL_SERVER=sqlserver
SQL_DATABASE=JobMarketDW
SQL_USERNAME=sa
SQL_PASSWORD=YourStrong!Passw0rd2024!

# Kafka Configuration
KAFKA_HOST=kafka
KAFKA_PORT=9092

# Scraping Configuration
SCRAPE_MAX_PAGES=50
SCRAPE_DELAY=2.0
```

### Data Pipeline Configuration
Edit `main.py` to customize:
- Number of pages to scrape per source
- Data quality thresholds
- Processing batch sizes
- Output formats

## 📊 Data Flow

```
Web Sources → Bronze Layer → Silver Layer → Gold Layer → SQL Server
     ↓              ↓              ↓              ↓
   Raw Data    Cleaned Data   Analytics      Warehouse
     ↓              ↓              ↓              ↓
  CSV Files    CSV Files     CSV Files     Relational DB
     ↓              ↓              ↓              ↓
   Kafka       Kafka         Kafka         Dashboards
  Streaming   Streaming     Streaming      Power BI
```

## 🛠️ Development

### Local Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run specific components
python -c "from scraping.indeed_scraper import scrape_indeed; scrape_indeed()"
python -c "from transformation.silver_transformation import SilverLayer; SilverLayer().process_all_sources()"
```

### Testing
```bash
# Run unit tests
python -m pytest tests/

# Test data pipeline
python main.py --test

# Validate data quality
python -c "from utils.data_quality import validate_data_completeness; print(validate_data_completeness(pd.read_csv('data/silver/all_sources_cleaned.csv')))"
```

### Adding New Data Sources
1. Create new scraper in `scraping/` directory
2. Implement `scrape_*()` function
3. Add to `main.py` pipeline
4. Update Airflow DAG
5. Add to dashboard filters

## 📈 Monitoring & Logging

### Logs Location
- Application logs: `logs/job_market_pipeline.log`
- Airflow logs: Container logs
- Database logs: SQL Server logs

### Health Checks
```bash
# Check service health
docker-compose ps

# View application logs
docker-compose logs job_market_app

# Database connectivity test
docker-compose exec sqlserver /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P YourStrong!Passw0rd2024! -Q "SELECT COUNT(*) FROM Jobs"
```

### Performance Metrics
- Scraping rate: jobs/second
- Processing time: per batch
- Data quality scores: completeness percentages
- Storage usage: database size

## 🔒 Security Considerations

### Database Security
- Change default passwords in production
- Use strong passwords for SQL Server
- Enable encryption for data in transit
- Implement proper access controls

### Web Scraping Ethics
- Respect robots.txt files
- Implement reasonable delays between requests
- Don't overload target servers
- Cache results to minimize repeated requests

### Container Security
- Use non-root users in containers
- Keep base images updated
- Scan for vulnerabilities
- Limit resource usage

## 🚀 Deployment Options

### Docker (Recommended)
```bash
# Production deployment
docker-compose -f docker-compose.prod.yml up -d

# With custom configuration
docker-compose --env-file .env.prod up -d
```

### Kubernetes
```bash
# Deploy to Kubernetes cluster
kubectl apply -f k8s/

# Scale components
kubectl scale deployment job-market-app --replicas=3
```

### Cloud Deployment
- **AWS**: ECS, EKS, or Lambda
- **Azure**: AKS or Container Instances
- **GCP**: GKE or Cloud Run

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-scraper`
3. Make changes and test thoroughly
4. Submit pull request with detailed description

### Code Standards
- Follow PEP 8 style guide
- Add docstrings to all functions
- Include unit tests for new features
- Update documentation

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Database Connection Failed**
```bash
# Check SQL Server container
docker-compose logs sqlserver

# Test connection manually
docker-compose exec sqlserver /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P YourStrong!Passw0rd2024! -Q "SELECT 1"
```

**Scraping Blocked**
- Increase delays between requests
- Rotate user agents
- Check target website's terms of service
- Consider using official APIs if available

**Memory Issues**
- Reduce batch sizes in processing
- Increase container memory limits
- Process data in chunks
- Monitor resource usage

**Pipeline Failures**
- Check Airflow UI for task failures
- Review application logs
- Validate input data formats
- Test components individually

### Support
- Check existing issues on GitHub
- Review documentation thoroughly
- Provide detailed error messages
- Include environment information

## 📈 Roadmap

### Phase 1 (Current)
- ✅ Multi-platform web scraping
- ✅ Medallion architecture implementation
- ✅ SQL Server data warehouse
- ✅ Docker containerization
- ✅ Basic dashboards

### Phase 2 (Next)
- 🔄 Machine learning for job matching
- 🔄 Advanced NLP for resume parsing
- 🔄 Real-time alerting system
- 🔄 API endpoints for data access
- 🔄 Multi-language support

### Phase 3 (Future)
- 🔄 Big Data processing (Spark)
- 🔄 Advanced analytics and predictions
- 🔄 Mobile application
- 🔄 Integration with job boards APIs
- 🔄 Global expansion

---

**Built with ❤️ for the data engineering community**