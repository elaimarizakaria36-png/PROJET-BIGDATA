# SQL Server Database Setup Guide

## ✓ Database Created Successfully

The `NewsDW` (News Data Warehouse) database has been created on your SQL Server instance:

```
Server: DESKTOP-GSG7AD1\SQLEXPRESS
Database: NewsDW
Status: Ready
```

---

## Database Schema

### Articles Table

The main table stores all scraped news articles:

```sql
CREATE TABLE Articles (
    id INT PRIMARY KEY IDENTITY(1,1),
    title NVARCHAR(MAX),
    author NVARCHAR(200),
    category NVARCHAR(100),
    content NVARCHAR(MAX),
    publication_date DATETIME,
    url NVARCHAR(MAX),
    source NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE(),
    updated_at DATETIME DEFAULT GETDATE()
)
```

**Columns:**
| Column | Type | Description |
|--------|------|-------------|
| id | INT | Primary key, auto-increment |
| title | NVARCHAR(MAX) | Article headline |
| author | NVARCHAR(200) | Author name |
| category | NVARCHAR(100) | Article category |
| content | NVARCHAR(MAX) | Article body |
| publication_date | DATETIME | Date published |
| url | NVARCHAR(MAX) | Article URL |
| source | NVARCHAR(100) | Source (CNN, Hespress) |
| created_at | DATETIME | Record creation timestamp |
| updated_at | DATETIME | Record update timestamp |

---

## Indexes

Three indexes have been created for optimal query performance:

```sql
-- Performance index for filtering by source and date
CREATE INDEX idx_source_date ON Articles(source, publication_date);

-- Performance index for category filtering
CREATE INDEX idx_category ON Articles(category);

-- Performance index for time-based queries
CREATE INDEX idx_publication_date ON Articles(publication_date);
```

---

## Views

Pre-built views for common analytical queries:

### 1. v_articles_by_source
Articles count grouped by news source
```sql
SELECT source, COUNT(*) as article_count, MAX(publication_date) as last_date
FROM Articles
GROUP BY source;
```

### 2. v_articles_by_category
Articles distribution by category
```sql
SELECT category, COUNT(*) as article_count
FROM Articles
WHERE category IS NOT NULL
GROUP BY category;
```

### 3. v_articles_timeline
Articles over time for trend analysis
```sql
SELECT CAST(publication_date AS DATE) as date, COUNT(*) as count
FROM Articles
GROUP BY CAST(publication_date AS DATE);
```

---

## Stored Procedures

### sp_get_articles_by_source
Retrieve articles from a specific source

**Usage:**
```sql
EXEC sp_get_articles_by_source @source = 'CNN';
```

### sp_get_articles_by_category
Retrieve articles from a specific category

**Usage:**
```sql
EXEC sp_get_articles_by_category @category = 'Business';
```

### sp_get_top_authors
Get the most prolific authors

**Usage:**
```sql
EXEC sp_get_top_authors @limit = 10;
```

---

## Sample Data

The database contains 3 sample articles:

| Source | Title | Category | Author |
|--------|-------|----------|--------|
| CNN | Breaking: Market Rally Continues | Business | John Doe |
| Hespress | Technology: AI Advances Rapidly | Technology | Jane Smith |
| CNN | Sports: Championship Game Tomorrow | Sports | Mike Johnson |

---

## Connecting from Python

### Method 1: Using pyodbc (Recommended)

```python
import pyodbc

# Connection string
server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
database = 'NewsDW'
connection_string = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={database};Trusted_Connection=yes;'

# Connect
conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

# Execute query
cursor.execute('SELECT * FROM Articles WHERE source = ?', ('CNN',))
rows = cursor.fetchall()
```

### Method 2: Using pandas and sqlalchemy

```python
import pandas as pd
from sqlalchemy import create_engine

# Connection string for SQLAlchemy
server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
database = 'NewsDW'
driver = 'ODBC Driver 17 for SQL Server'
connection_string = f'mssql+pyodbc:///?odbc_connect=Driver={{{driver}}};Server={server};Database={database};Trusted_Connection=yes;'

# Create engine
engine = create_engine(connection_string)

# Read data
df = pd.read_sql('SELECT * FROM Articles', engine)
```

---

## Connecting from Power BI

1. Open Power BI Desktop
2. Get Data → SQL Server
3. Server: `DESKTOP-GSG7AD1\SQLEXPRESS`
4. Database: `NewsDW`
5. Select tables:
   - Articles
   - v_articles_by_source
   - v_articles_by_category
   - v_articles_timeline

---

## Connecting from SQL Server Management Studio (SSMS)

1. Open SSMS
2. Server name: `DESKTOP-GSG7AD1\SQLEXPRESS`
3. Authentication: Windows Authentication
4. Connect
5. Expand Databases → NewsDW

---

## Loading Data from Silver Layer

Use the provided Python script to load cleaned data:

```powershell
python warehouse/load_to_sql.py
```

This script:
- Reads cleaned CSV files from `data/silver/`
- Inserts them into the Articles table
- Displays summary statistics

---

## Common SQL Queries

### Get all articles from CNN
```sql
SELECT title, author, publication_date, url
FROM Articles
WHERE source = 'CNN'
ORDER BY publication_date DESC;
```

### Count articles by source
```sql
SELECT source, COUNT(*) as count
FROM Articles
GROUP BY source;
```

### Get most recent articles
```sql
SELECT TOP 10 title, source, publication_date
FROM Articles
ORDER BY publication_date DESC;
```

### Search articles by keyword
```sql
SELECT * FROM Articles
WHERE title LIKE '%market%' OR content LIKE '%market%'
ORDER BY publication_date DESC;
```

### Get articles from specific date range
```sql
SELECT * FROM Articles
WHERE publication_date BETWEEN '2026-05-01' AND '2026-05-11'
ORDER BY publication_date DESC;
```

---

## Backup and Maintenance

### Backup Database (SSMS)

1. Right-click `NewsDW` → Tasks → Back Up
2. Select backup location
3. Click OK

### Backup Database (SQL Query)

```sql
BACKUP DATABASE NewsDW
TO DISK = 'C:\Backups\NewsDW_backup.bak'
WITH INIT, DESCRIPTION = 'Full backup of NewsDW';
```

---

## Troubleshooting

### Connection Issues

**Error:** `Named Pipes Provider: Could not open a connection to SQL Server`

**Solutions:**
- Verify SQL Server service is running: `Services.msc`
- Check service status: `NET START | FINDSTR MSSQL`
- Restart service if needed: `NET RESTART MSSQL$SQLEXPRESS`

### ODBC Driver Issues

**Error:** `ODBC Driver 17 for SQL Server not found`

**Solution:**
- Install Microsoft ODBC Driver: [Download](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

### Pyodbc Installation Issues

```powershell
# Install with pip
pip install pyodbc

# Or with conda
conda install -c anaconda pyodbc
```

---

## Performance Tips

1. **Indexing**: Use indexed columns in WHERE clauses
2. **Partitioning**: Partition by date for large datasets
3. **Compression**: Enable compression for large text fields
4. **Statistics**: Update statistics regularly for query optimization

```sql
-- Update statistics
EXEC sp_updatestats;

-- Check table size
EXEC sp_spaceused 'Articles';
```

---

## Next Steps

1. ✓ Database created
2. ✓ Tables and indexes created
3. ✓ Views and procedures created
4. ✓ Sample data inserted
5. → Load data from Silver layer: `python warehouse/load_to_sql.py`
6. → Connect Power BI to NewsDW
7. → Create dashboards and reports

---

## Files Reference

- **SQL Setup**: `warehouse/NewsDB_Setup.sql`
- **Python Database Creator**: `warehouse/create_database.py`
- **Data Loader**: `warehouse/load_to_sql.py`
- **Configuration**: `config.py` (SQL_SERVER_CONFIG)

---

## Support

For more information:
- [SQL Server Documentation](https://learn.microsoft.com/en-us/sql/)
- [ODBC Drivers](https://learn.microsoft.com/en-us/sql/connect/odbc/microsoft-odbc-driver-for-sql-server)
- [pyodbc Documentation](https://github.com/mkleehammer/pyodbc/wiki)
- [SQLAlchemy MSSQL](https://docs.sqlalchemy.org/en/20/dialects/mssql.html)

