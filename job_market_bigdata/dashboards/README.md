# Job Market Analytics Dashboards

This directory contains dashboard templates for visualizing job market analytics data.

## Available Dashboards

### 1. Streamlit Dashboard (`job_market_dashboard.py`)

An interactive web-based dashboard built with Streamlit and Plotly.

#### Features:
- **Real-time Metrics**: Total jobs, companies, average jobs per company, data sources
- **Jobs by Source**: Bar chart showing job distribution across different platforms
- **Top Companies**: Horizontal bar chart of companies with most job postings
- **Contract Type Distribution**: Pie chart of employment contract types
- **Location Analysis**: Top locations by job count
- **Temporal Analysis**: Job publication trends over time
- **Skills Analysis**: Most in-demand skills visualization
- **Interactive Filters**: Filter by date range, source, and contract type
- **Raw Data Table**: Browse individual job postings

#### Running the Dashboard:

**Using Docker:**
```bash
docker-compose up dashboard
```

**Standalone:**
```bash
pip install -r requirements.txt
streamlit run dashboards/job_market_dashboard.py
```

Access at: http://localhost:8501

### 2. Power BI Template (`powerbi_template.m`)

A Power BI template with pre-configured data model and queries.

#### Features:
- **Direct SQL Server Connection**: Connects directly to JobMarketDW database
- **Calculated Columns**: Year, Month, Week, Day of Week for time analysis
- **Skills Extraction**: Parses skills data for advanced analytics
- **Data Quality Metrics**: Includes data quality scores
- **Optimized Queries**: Efficient data loading and transformation

#### Setup Instructions:

1. **Open Power BI Desktop**
2. **Create New Report** or open existing
3. **Get Data** → **Blank Query**
4. **Advanced Editor** (in Query Editor)
5. **Paste the M code** from `powerbi_template.m`
6. **Update Connection Parameters**:
   - `ServerName`: Your SQL Server instance (e.g., "localhost" or container name)
   - `DatabaseName`: "JobMarketDW"
   - `Username`: Database username
   - `Password`: Database password
7. **Close & Apply**
8. **Create Visualizations**

#### Recommended Visualizations:

**Page 1: Overview**
- Card visuals: Total Jobs, Total Companies, Average Jobs/Company
- Bar chart: Jobs by Source
- Pie chart: Contract Type Distribution

**Page 2: Company Analysis**
- Horizontal bar chart: Top Companies by Job Count
- Table: Company details with contact info

**Page 3: Location Insights**
- Map visualization: Jobs by location
- Bar chart: Top Locations
- Treemap: Location hierarchy

**Page 4: Skills & Requirements**
- Word cloud: Most demanded skills
- Bar chart: Skills frequency
- Scatter plot: Skills vs Salary (if salary data available)

**Page 5: Temporal Trends**
- Line chart: Jobs over time
- Area chart: Weekly trends
- Calendar heatmap: Daily activity

**Page 6: Data Quality**
- Gauge charts: Data completeness scores
- Table: Quality metrics by source

## Configuration

### Environment Variables

Set these environment variables for database connection:

```bash
# For Streamlit Dashboard
SQL_SERVER=localhost
SQL_DATABASE=JobMarketDW
SQL_USERNAME=sa
SQL_PASSWORD=YourStrong!Passw0rd2024!

# For Power BI
# Update the parameters directly in the M query
```

### Database Requirements

Ensure your SQL Server database has the `Jobs` table with the following columns:
- id (INT, Primary Key)
- title (NVARCHAR(MAX))
- company (NVARCHAR(255))
- location (NVARCHAR(255))
- salary (NVARCHAR(100))
- contract_type (NVARCHAR(100))
- skills (NVARCHAR(MAX))
- skills_extracted (NVARCHAR(MAX))
- top_keywords (NVARCHAR(MAX))
- language (NVARCHAR(10))
- publication_date (DATETIME)
- source (NVARCHAR(100))
- processed_date (DATETIME)
- data_quality_score (NVARCHAR(20))

## Troubleshooting

### Streamlit Dashboard Issues:

**Connection Error:**
- Verify SQL Server is running and accessible
- Check environment variables
- Ensure ODBC driver is installed

**No Data Displayed:**
- Run the data pipeline first: `python main.py`
- Check database for data
- Verify table schema matches expectations

### Power BI Issues:

**Connection Failed:**
- Update server name and credentials in M query
- Ensure SQL Server allows remote connections
- Check firewall settings

**Query Errors:**
- Verify database and table names
- Check column data types
- Ensure user has SELECT permissions

## Performance Optimization

### Streamlit Dashboard:
- Data is cached for 5 minutes to improve performance
- Use filters to reduce data processing
- Consider pagination for large datasets

### Power BI:
- Use Import mode for better performance with historical data
- Create aggregations for large datasets
- Schedule refreshes during off-peak hours

## Customization

### Adding New Metrics:
1. Add calculated columns in the data loading functions
2. Create new visualization functions
3. Add them to the main dashboard layout

### Custom Styling:
- Modify Streamlit theme in `.streamlit/config.toml`
- Customize Power BI themes and colors
- Add company branding and logos

## Support

For issues or questions:
1. Check the main project README
2. Verify data pipeline execution
3. Review database logs
4. Check dashboard logs for errors