# 🚀 Quick Start Guide

## 5-Minute Setup

### Option 1: Local Execution (Recommended for Testing)

```bash
# 1. Navigate to project
cd "c:\Users\hp\OneDrive\Documents\Desktop\projet bigdata\news_bigdata_project"

# 2. Activate virtual environment
venv\Scripts\activate

# 3. Run the complete pipeline
venv\Scripts\python main.py
```

✅ **Output**: 
- 20+ articles scraped
- Data cleaned and validated
- SQL Server loaded
- Ready for Power BI

**Time**: ~30 seconds

---

### Option 2: Docker Deployment (Recommended for Production)

```bash
# 1. Navigate to project
cd "c:\Users\hp\OneDrive\Documents\Desktop\projet bigdata\news_bigdata_project"

# 2. Start all services
docker-compose up -d

# 3. Check status
docker-compose ps
```

✅ **Services Running**:
- SQL Server on `localhost:1433`
- Python Pipeline (auto-runs)
- Kafka on `localhost:9092` (optional)

**Time**: ~2 minutes

---

## ✅ Verify Installation

### Check Data in SQL Server

```bash
# Connect to SQL Server
sqlcmd -S "DESKTOP-GSG7AD1\SQLEXPRESS" -d "NewsDW"

# Count articles
> SELECT COUNT(*) FROM Articles;
> GO
```

Expected output: `23` (or your current article count)

---

## 📊 Create Power BI Dashboard

### Steps:
1. Open **Power BI Desktop**
2. Click **Get Data** → **SQL Server**
3. Enter:
   - Server: `DESKTOP-GSG7AD1\SQLEXPRESS`
   - Database: `NewsDW`
4. Load `Articles` table
5. Create visualizations

📖 **Detailed Guide**: See [POWERBI_SETUP.md](POWERBI_SETUP.md)

---

## 📁 Project Structure

```
news_bigdata_project/
├── main.py                    # Run this to start pipeline
├── config.py                  # Configuration
├── requirements.txt           # Dependencies
│
├── scraping/                  # Web scraping
├── ingestion/                 # Bronze layer
├── transformation/            # Silver & Gold layers
├── warehouse/                 # SQL Server integration
├── utils/                     # Data quality validation
│
├── data/
│   ├── bronze/               # Raw data
│   ├── silver/               # Cleaned data
│   └── gold/                 # Analytics
│
├── COMPLETE_PIPELINE.md      # Full documentation
├── POWERBI_SETUP.md          # Power BI guide
└── DOCKER_SETUP.md           # Docker guide
```

---

## 🔍 Common Tasks

### Run Web Scraping Only
```bash
venv\Scripts\python ingestion/bronze_ingestion.py
```

### Clean Data (Silver Layer)
```bash
venv\Scripts\python transformation/silver_transformation.py
```

### Generate Analytics (Gold Layer)
```bash
venv\Scripts\python transformation/gold_analytics.py
```

### Load to SQL Server
```bash
venv\Scripts\python warehouse/load_to_sqlserver.py
```

### Check Data Quality
```bash
venv\Scripts\python -m utils.data_quality
```

---

## 📈 Pipeline Status

Run the verification script:
```bash
venv\Scripts\python warehouse/verify_database.py
```

Output:
```
✓ Connected to SQL Server
✓ Database 'NewsDW' exists
✓ Table 'Articles' exists with 23 records
✓ Views created
✓ Indexes ready
```

---

## 🚨 Troubleshooting

| Issue | Solution |
|-------|----------|
| **SQL Server not found** | Run: `sqlcmd -S "DESKTOP-GSG7AD1\SQLEXPRESS" -Q "SELECT @@VERSION"` |
| **No articles scraped** | Check internet connection; verify website URLs in scrapers |
| **Data not in database** | Run: `venv\Scripts\python warehouse/load_to_sqlserver.py` |
| **Docker won't start** | Check Docker Desktop is running; verify port 1433 is free |
| **Power BI connection failed** | Verify SQL Server is accessible; check Windows firewall |

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [COMPLETE_PIPELINE.md](COMPLETE_PIPELINE.md) | Full architecture & features |
| [POWERBI_SETUP.md](POWERBI_SETUP.md) | Dashboard creation guide |
| [DOCKER_SETUP.md](DOCKER_SETUP.md) | Container deployment |
| [MEDALLION_ARCHITECTURE.md](MEDALLION_ARCHITECTURE.md) | Data layer details |

---

## 🎯 Next Steps

1. ✅ **Run pipeline**: `python main.py`
2. ✅ **Verify data**: Check SQL Server
3. ✅ **Create dashboard**: Open Power BI
4. ✅ **Deploy**: Use Docker for production

---

## 💡 Tips

- Use `venv\Scripts\python` (not `python`) to ensure correct environment
- Monitor logs: `docker-compose logs -f`
- Data persists in `data/` directory
- Backups available in `warehouse/`

---

## 📞 Help

- Check specific guide in [COMPLETE_PIPELINE.md](COMPLETE_PIPELINE.md)
- Review error messages in `logs/` directory
- Verify SQL Server is running and accessible

---

**Ready?** Start with: `venv\Scripts\python main.py`

**Time to first results**: 30 seconds ⏱️
