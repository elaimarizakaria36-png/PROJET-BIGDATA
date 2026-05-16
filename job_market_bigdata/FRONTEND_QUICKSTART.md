# 🚀 Frontend Quick Start Guide

Complete guide to running and using the Job Market Analytics Platform frontend.

## ⚡ Quick Start (5 minutes)

### 1️⃣ Install Dependencies
```bash
# Navigate to frontend directory
cd frontend

# Install required packages
pip install -r requirements.txt
```

### 2️⃣ Set Environment Variables
```bash
# Windows (PowerShell)
$env:SQL_SERVER = "localhost"
$env:SQL_DATABASE = "JobMarketDW"
$env:SQL_USERNAME = "sa"
$env:SQL_PASSWORD = "YourStrong!Passw0rd2024!"

# Windows (Command Prompt)
set SQL_SERVER=localhost
set SQL_DATABASE=JobMarketDW
set SQL_USERNAME=sa
set SQL_PASSWORD=YourStrong!Passw0rd2024!

# Linux/Mac
export SQL_SERVER=localhost
export SQL_DATABASE=JobMarketDW
export SQL_USERNAME=sa
export SQL_PASSWORD=YourStrong!Passw0rd2024!
```

### 3️⃣ Run the Dashboard
```bash
# Option 1: Direct command
streamlit run frontend/app.py

# Option 2: Using Python script launcher
python run_frontend.py

# Option 3: With Docker
docker-compose up dashboard
```

### 4️⃣ Access the Dashboard
Open your browser to:
```
http://localhost:8501
```

## 📊 Dashboard Pages

### Home (Main Dashboard)
- **URL**: http://localhost:8501
- **Features**:
  - KPI cards with main metrics
  - Top 10 companies hiring
  - Top 15 demanded skills
  - Top 15 cities by jobs
  - Employment contract types pie chart
  - Jobs by source platform
  - Job publication trends over time
  - Searchable jobs table

**Filters Available**:
- Date range picker
- Multi-select sources
- Multi-select cities
- Multi-select contract types
- Real-time search (title, company, skills)

---

### Job Search
- **URL**: http://localhost:8501/Job_Search
- **Features**:
  - Search by job title (e.g., "Data Engineer", "Python Developer")
  - Search by company name
  - Search by location
  - Filter by contract type (CDI, CDD, Stage, Freelance)
  - Filter by job source (Indeed, LinkedIn, Rekrute, Emploi.ma)
  - Filter by required skills
  - View job statistics
  - Display results as cards
  - Export to CSV

**Example Searches**:
```
Title: "Data Engineer"
Company: "Google"
Location: "Paris"
Contract: "CDI"
Skills: "Python, SQL"
```

---

### Skills Analysis
- **URL**: http://localhost:8501/Skills_Analysis
- **Features**:
  - Top N skills ranking (adjustable 5-50)
  - Skills statistics
  - Skill categorization:
    - 🐍 Programming Languages
    - 💾 Databases
    - ☁️ Cloud Platforms
    - 📊 Data Tools
    - 🤖 AI/ML
    - 🔧 DevOps
    - 📈 Analytics
  - Popular skill combinations
  - Skills distribution by job source
  - Export skills list as CSV

**Key Insights**:
- Most demanded skills across all jobs
- Which skills appear together most often
- How skills vary by job source

---

### Market Trends
- **URL**: http://localhost:8501/Market_Trends
- **Features**: Organized in 4 tabs

#### Tab 1: Overall Trends
- Daily job publications
- Weekly job count
- Contract type distribution over time

#### Tab 2: AI Jobs
- AI job count and percentage
- AI job growth trend
- Top companies hiring for AI
- AI-related job analysis

#### Tab 3: Geographic Analysis
- Top 15 locations by job count
- Top locations for AI jobs
- Geographic distribution

#### Tab 4: Company Analysis
- Top 20 hiring companies
- AI hiring percentage per company
- Detailed company statistics

---

### About & Documentation
- **URL**: http://localhost:8501/About
- **Features**:
  - Project overview
  - Technology stack
  - How to use each feature
  - Architecture explanation
  - FAQs
  - Support information
  - Data schema documentation

## 🎯 Common Use Cases

### Use Case 1: Find Data Engineer Jobs in Paris
1. Go to **Job Search** page
2. Enter "Data Engineer" in Job Title field
3. Enter "Paris" in Location field
4. Select "CDI" in Contract Type (optional)
5. Click search
6. Review results and export if needed

### Use Case 2: What Skills Should I Learn?
1. Go to **Skills Analysis** page
2. View top 20 skills
3. Check skill categories
4. Look at skill combinations
5. See how skills vary by source
6. Export the list for your records

### Use Case 3: Track AI Job Growth
1. Go to **Market Trends** page
2. Click **AI Jobs** tab
3. View AI job count and percentage
4. See growth trend over time
5. Check top AI hiring companies

### Use Case 4: Analyze Company Hiring
1. Go to **Market Trends** page
2. Click **Company Analysis** tab
3. View top hiring companies
4. See their AI hiring percentage
5. Check details for specific companies

### Use Case 5: Find Jobs with Specific Skills
1. Go to **Job Search** page
2. Enter desired skill (e.g., "Kubernetes")
3. Optionally add location and company filters
4. Review matching jobs
5. Export results

## 🔌 Connection Issues

### Error: "Database connection failed"

**Solutions**:
1. Check SQL Server is running
   ```bash
   # SQL Server should be accessible
   telnet localhost 1433
   ```

2. Verify environment variables are set
   ```bash
   # Check Windows
   echo %SQL_SERVER%
   
   # Check Linux/Mac
   echo $SQL_SERVER
   ```

3. Test connection manually
   ```bash
   # Using sqlcmd
   sqlcmd -S localhost -U sa -P YourPassword -Q "SELECT 1"
   ```

4. Check firewall settings
   - Ensure port 1433 is not blocked
   - Allow Python to access network

### Error: "No data available"

**Solutions**:
1. Run the data pipeline first
   ```bash
   python main.py
   ```

2. Check data exists in database
   ```sql
   SELECT COUNT(*) FROM Jobs
   ```

3. Wait for data pipeline to complete (5-30 minutes)

### Error: "Module not found"

**Solutions**:
1. Install missing packages
   ```bash
   pip install -r requirements.txt
   ```

2. Check Python version (3.9+)
   ```bash
   python --version
   ```

3. Use virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

## 🎨 Customization

### Change Dashboard Colors
Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#3498db"
backgroundColor = "#f8f9fa"
secondaryBackgroundColor = "#e8ecf1"
textColor = "#2c3e50"
```

### Add New Dashboard Page
1. Create file in `pages/` directory
2. Name format: `N_emoji_PageName.py`
3. Use same Streamlit structure
4. Will auto-appear in navigation

### Modify Dashboard Layout
Edit `app.py` main() function:
- Reorder sections
- Change chart types
- Add new filters
- Modify styling

## 📈 Performance Tips

1. **Cache Data**: Dashboard caches data for 5 minutes
2. **Use Filters**: Narrow data before visualization
3. **Search First**: Use search to find specific jobs
4. **Export Data**: Download results for offline analysis
5. **Browser Cache**: Clear browser cache if issues occur

## 🚀 Deployment

### Local Network Access
```bash
# Run on all interfaces
streamlit run frontend/app.py \
  --server.address 0.0.0.0 \
  --server.port 8501
```

### Docker Deployment
```bash
# Build image
docker build -f Dockerfile.dashboard -t job-market-dashboard .

# Run container
docker run -p 8501:8501 \
  -e SQL_SERVER=sqlserver \
  -e SQL_DATABASE=JobMarketDW \
  -e SQL_USERNAME=sa \
  -e SQL_PASSWORD=YourPassword \
  job-market-dashboard
```

### Production Server
```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn --workers 1 --timeout 60 -b 0.0.0.0:8501 \
  "streamlit.web.cli:_main_run_clExplored main.py:app"
```

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Charts](https://plotly.com/python/)
- [SQL Server Docs](https://docs.microsoft.com/en-us/sql/)
- [PyODBC Guide](https://github.com/mkleehammer/pyodbc)

## 🤝 Support

### Getting Help
1. Check the **About** page in the dashboard
2. Review [Frontend README](frontend/README.md)
3. Check [Main Project README](README.md)
4. Look at example queries in code comments

### Reporting Issues
1. Check error messages in dashboard
2. Check browser console (F12)
3. Review Streamlit logs
4. Submit issue with:
   - Error message
   - Steps to reproduce
   - Environment details

## ✨ Features Summary

| Feature | Page | Available |
|---------|------|-----------|
| KPI Dashboard | Home | ✅ |
| Job Search | Job Search | ✅ |
| Advanced Filters | Home/Search | ✅ |
| Skills Analysis | Skills | ✅ |
| Skill Categories | Skills | ✅ |
| Market Trends | Trends | ✅ |
| AI Job Tracking | Trends | ✅ |
| Company Analysis | Trends | ✅ |
| CSV Export | All | ✅ |
| Real-time Updates | All | ✅ (5 min cache) |
| Interactive Charts | All | ✅ |
| Mobile Responsive | All | ✅ |

---

**Questions?** Check the [About](http://localhost:8501/About) page for FAQs and more information!

**Ready to start?** Run `python run_frontend.py` or `streamlit run frontend/app.py` 🚀
