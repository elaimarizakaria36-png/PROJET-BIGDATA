# 📊 Job Market Analytics Platform - Frontend

Interactive Streamlit dashboard for exploring IT & AI job market data with real-time analytics and insights.

## 🎯 Features

### Main Dashboard (Home)
- **Real-time KPIs**: Total jobs, companies, cities, data sources
- **Top Companies Chart**: See which companies are hiring most
- **Top Skills Chart**: Identify most demanded technical skills
- **Location Analysis**: Jobs distribution by geography
- **Contract Types**: Employment type breakdown
- **Temporal Trends**: Job publication trends over time
- **Advanced Filtering**: Date range, location, source, contract type
- **Search Functionality**: Find jobs by title, company, or skills

### Job Search Page
- **Advanced Search**: Filter by title, company, location, skills
- **Contract Type Filter**: CDI, CDD, Stage, Freelance, Alternance
- **Source Filter**: Indeed, LinkedIn, Rekrute, Emploi.ma
- **Job Cards**: Beautiful card layout with details
- **Export**: Download results as CSV

### Skills Analysis Page
- **Top Skills List**: 5-50 most demanded skills
- **Skills Statistics**: Unique skills count, frequency analysis
- **Skill Categories**: Programming, Cloud, AI/ML, DevOps, etc.
- **Skill Combinations**: Popular skill pairs and triplets
- **Source Breakdown**: See skill distribution across job platforms
- **Export Data**: Download skills list as CSV

### Market Trends Page
- **Overall Trends**: Daily, weekly job publication patterns
- **AI Jobs Growth**: Track machine learning and AI hiring
- **Geographic Analysis**: Jobs by location and AI concentration
- **Company Analysis**: Top hiring companies and their trends
- **Tabs Navigation**: Easy switching between trend views

### About Page
- **Project Documentation**: Complete platform overview
- **Architecture Explanation**: Medallion architecture details
- **How-to Guides**: Using each feature
- **Technology Stack**: Tools and frameworks
- **FAQs**: Common questions answered
- **Quick Links**: Navigation helper

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9+
- SQL Server (local or Docker)
- Streamlit library
- Pandas, Plotly, PyODBC

### 1. Install Dependencies

```bash
# Using pip
pip install streamlit pandas plotly pyodbc

# Or from requirements.txt
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file or set environment variables:

```bash
# Database Configuration
export SQL_SERVER=localhost
export SQL_DATABASE=JobMarketDW
export SQL_USERNAME=sa
export SQL_PASSWORD=YourStrong!Passw0rd2024!
```

### 3. Run the Dashboard

```bash
# From the frontend directory
cd frontend

# Start Streamlit app
streamlit run app.py

# Or specify host and port
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### 4. Access the Dashboard

Open your browser and navigate to:
```
http://localhost:8501
```

## 📁 Project Structure

```
frontend/
├── app.py                          # Main dashboard application
├── config.py                       # Configuration and utilities
├── requirements.txt               # Python dependencies
├── .streamlit/
│   └── config.toml               # Streamlit configuration
├── pages/
│   ├── 1_🔍_Job_Search.py        # Job search page
│   ├── 2_🎯_Skills_Analysis.py   # Skills analysis page
│   ├── 3_📈_Market_Trends.py     # Market trends page
│   └── 4_ℹ️_About.py             # About & documentation
├── assets/                        # Images and static files
└── README.md                      # This file
```

## 🎨 Features Breakdown

### Dashboard Home (`app.py`)

**Main Components:**
1. **KPI Cards**: 5 metric cards showing key statistics
2. **Top Companies**: Horizontal bar chart (top 10)
3. **Top Skills**: Horizontal bar chart (top 15)
4. **Jobs by Location**: Top 15 cities
5. **Contract Distribution**: Pie chart
6. **Source Distribution**: Bar chart
7. **Temporal Trends**: Line chart with job publication history
8. **Jobs Table**: Searchable dataframe with job details

**Filters:**
- Date range picker
- Multi-select for sources
- Multi-select for cities
- Multi-select for contract types
- Real-time search for title, company, skills

### Job Search Page (`pages/1_🔍_Job_Search.py`)

**Features:**
- Search by job title (e.g., "Data Engineer")
- Search by company name
- Search by location
- Filter by contract type
- Filter by source platform
- Filter by required skills
- Result statistics
- Job listings as cards
- CSV export

**Search Combinations:**
You can combine multiple filters to find exactly what you're looking for.

### Skills Analysis Page (`pages/2_🎯_Skills_Analysis.py`)

**Features:**
- Top N skills visualization (configurable 5-50)
- Skills statistics (unique count, frequency)
- Skill categorization:
  - Programming Languages (Python, Java, etc.)
  - Databases (SQL, MongoDB, etc.)
  - Cloud Platforms (AWS, Azure, etc.)
  - Data Tools (Spark, Kafka, etc.)
  - AI/ML (TensorFlow, PyTorch, etc.)
  - DevOps (Docker, Kubernetes, etc.)
  - Analytics (Tableau, Power BI, etc.)
- Skill combinations analysis
- Skills by source platform
- Export skills data

### Market Trends Page (`pages/3_📈_Market_Trends.py`)

**Tabs:**

1. **Overall Trends**
   - Daily job publications
   - Weekly trends
   - Contract type evolution

2. **AI Jobs**
   - AI-related job count
   - AI job percentage
   - AI job growth trend
   - Top AI hiring companies

3. **Geographic Analysis**
   - Top 15 locations by jobs
   - Top locations for AI jobs
   - Geographic distribution

4. **Company Analysis**
   - Top 20 companies by hiring
   - AI hiring percentage
   - Company details table

## 🔧 Configuration

### Streamlit Config (`.streamlit/config.toml`)

Key settings:
- **Theme Colors**: Customize primary, secondary, text colors
- **Page Config**: Browser title, layout, sidebar state
- **Server Settings**: Host, port, upload size limits
- **Logger Settings**: Error reporting level

### Environment Variables

Required for database connection:
```bash
SQL_SERVER          # SQL Server host (default: localhost)
SQL_DATABASE        # Database name (default: JobMarketDW)
SQL_USERNAME        # Database user (default: sa)
SQL_PASSWORD        # Database password
```

### Custom Styling

You can customize Streamlit appearance in `app.py`:

```python
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)
```

## 📊 Data Requirements

The dashboard expects a SQL Server database with a `Jobs` table containing:

```sql
CREATE TABLE Jobs (
    id INT PRIMARY KEY,
    title NVARCHAR(MAX),
    company NVARCHAR(255),
    location NVARCHAR(255),
    salary NVARCHAR(100),
    contract_type NVARCHAR(100),
    skills NVARCHAR(MAX),
    skills_extracted NVARCHAR(MAX),
    top_keywords NVARCHAR(MAX),
    language NVARCHAR(10),
    publication_date DATETIME,
    source NVARCHAR(100),
    processed_date DATETIME,
    data_quality_score NVARCHAR(20)
);
```

## 🎓 Usage Examples

### Finding Data Engineer Jobs in Paris
1. Go to **Job Search**
2. Enter "Data Engineer" in Job Title
3. Enter "Paris" in Location
4. Click search

### Analyzing AI Skills Demand
1. Go to **Skills Analysis**
2. Filter for "AI" in the skill search
3. View top AI-related skills
4. See skill combinations

### Tracking AI Job Growth
1. Go to **Market Trends**
2. Click on **AI Jobs** tab
3. View AI job growth trend
4. See top AI hiring companies

### Comparing Locations
1. Go to **Home Dashboard**
2. Adjust location filter in sidebar
3. See how metrics change by location
4. Use chart interactions to drill down

## 🔌 Integration with Docker

### Run with Docker

```bash
# Build the image
docker build -f Dockerfile.dashboard -t job-market-dashboard .

# Run container
docker run -p 8501:8501 \
  -e SQL_SERVER=sqlserver \
  -e SQL_DATABASE=JobMarketDW \
  -e SQL_USERNAME=sa \
  -e SQL_PASSWORD=YourPassword \
  job-market-dashboard

# Or use docker-compose
docker-compose up dashboard
```

### Environment Variables in Docker

Set via docker-compose or run command:
```yaml
environment:
  - SQL_SERVER=sqlserver
  - SQL_DATABASE=JobMarketDW
  - SQL_USERNAME=sa
  - SQL_PASSWORD=YourPassword
  - KAFKA_HOST=kafka
  - KAFKA_PORT=9092
```

## 🐛 Troubleshooting

### Database Connection Error
```
Error: Database connection failed
```

**Solutions:**
1. Check SQL Server is running
2. Verify connection string
3. Ensure firewall allows connection
4. Test manually with sqlcmd

```bash
sqlcmd -S localhost -U sa -P password -Q "SELECT 1"
```

### No Data Displayed
```
Error: No data available. Please run the data pipeline first.
```

**Solutions:**
1. Run the data pipeline: `python main.py`
2. Check data loaded in database
3. Verify database query works

### Slow Dashboard Performance
**Solutions:**
1. Increase data cache TTL
2. Reduce number of records displayed
3. Add database indexes
4. Use data sampling for large datasets

### Skills Not Appearing
**Solutions:**
1. Check skills_extracted column has data
2. Verify data quality scores
3. Ensure NLP processing completed
4. Check language detection

## 📈 Performance Tips

1. **Caching**: Dashboard uses `@st.cache_data` for 5-minute caching
2. **Filtering**: Use filters to reduce data before visualization
3. **Pagination**: Consider pagination for large result sets
4. **Indexes**: Add database indexes on frequently searched columns
5. **Batch Loading**: Load data in batches for better performance

## 🔐 Security

### Best Practices
1. Never hardcode credentials
2. Use environment variables
3. Use HTTPS in production
4. Limit database user permissions
5. Validate user inputs
6. Keep dependencies updated

### Database Security
```python
# ✅ Good - Use environment variables
password = os.getenv('SQL_PASSWORD')

# ❌ Bad - Hardcoded password
password = 'YourPassword123'
```

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Server Deployment
```bash
# Using systemd
sudo systemctl start streamlit-dashboard

# Using screen
screen -S dashboard streamlit run app.py
```

### Cloud Deployment
- **Streamlit Cloud**: Push to GitHub and deploy
- **AWS**: EC2 + Docker
- **Heroku**: Free tier with credit
- **Azure**: App Service

## 📚 Additional Resources

### Streamlit Documentation
- [Official Docs](https://docs.streamlit.io/)
- [API Reference](https://docs.streamlit.io/library/api-reference)
- [Component Gallery](https://streamlit.io/components)

### Data Visualization
- [Plotly Documentation](https://plotly.com/python/)
- [Pandas Documentation](https://pandas.pydata.org/)

### SQL Server
- [SQL Documentation](https://docs.microsoft.com/en-us/sql/)
- [PyODBC Documentation](https://github.com/mkleehammer/pyodbc)

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

### Areas for Contribution
- New visualizations
- Additional filters
- Performance improvements
- Documentation
- Bug fixes
- Mobile optimization

## 📝 Version History

- **v1.0.0** (May 2024): Initial release
  - Main dashboard
  - Job search
  - Skills analysis
  - Market trends
  - About page

## 📄 License

MIT License - See LICENSE file for details

---

**Built with ❤️ for the data and job market communities**

For issues or questions, please open an issue on GitHub or contact the team.
