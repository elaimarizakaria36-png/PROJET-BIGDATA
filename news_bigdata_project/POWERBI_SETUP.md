# Power BI Dashboard Setup Guide

## Overview
This guide will help you connect Power BI to the SQL Server News Data Warehouse and create interactive dashboards.

## Prerequisites
- Power BI Desktop installed (Download from: https://powerbi.microsoft.com/downloads/)
- SQL Server running with NewsDW database
- News data already loaded in Articles table

## Step 1: Connect to SQL Server

1. **Open Power BI Desktop**
2. Click **Get Data** → **SQL Server**
3. Enter connection details:
   - **Server**: `DESKTOP-GSG7AD1\SQLEXPRESS`
   - **Database**: `NewsDW`
4. Click **OK** → **Connect**
5. Select **Windows** authentication (if on domain) or **Database** (if using SQL login)
6. Click **Connect**

## Step 2: Load Tables

In the Navigator window:
- ☑ **Articles** (Main data table)
- ☑ **v_articles_by_source** (View)
- ☑ **v_articles_by_category** (View)
- ☑ **v_articles_timeline** (View)

Click **Load** to import the data.

## Step 3: Create Data Model

### Rename fields for clarity:
- `publication_date` → `Publication Date`
- `title` → `Article Title`
- `source` → `News Source`
- `category` → `Article Category`

### Set data types:
- Publication Date: **Date**
- Article Title: **Text**
- Content: **Text**
- URL: **Web URL**
- Source: **Text**
- Category: **Text**

## Step 4: Create Visualizations

### Dashboard 1: Overview
**Page: "Overview"**

1. **Card Visual** (Top Left)
   - Value: Count of Articles
   - Title: "Total Articles"

2. **Card Visual** (Top Middle)
   - Value: Count of DISTINCTCOUNT(Source)
   - Title: "News Sources"

3. **Card Visual** (Top Right)
   - Value: Count of DISTINCTCOUNT(Category)
   - Title: "Categories"

4. **Line Chart** (Bottom Left)
   - X-Axis: Publication Date (grouping by day/month)
   - Y-Axis: Count of Articles
   - Title: "Articles Over Time"

### Dashboard 2: Source Analysis
**Page: "By Source"**

1. **Pie Chart** (Left)
   - Legend: News Source
   - Values: Count of Articles
   - Title: "Articles by Source"

2. **Bar Chart** (Right)
   - Axis: News Source
   - Values: Count of Articles
   - Title: "Source Distribution"

3. **Table** (Bottom)
   - Columns: News Source, Article Count, Top Category
   - Title: "Source Details"

### Dashboard 3: Topic Analysis
**Page: "Topics"**

1. **Bar Chart** (Top)
   - Axis: Category
   - Values: Count of Articles
   - Title: "Articles by Category"
   - Sorting: Descending by count

2. **Matrix** (Bottom)
   - Rows: Category
   - Columns: News Source
   - Values: Count of Articles
   - Title: "Source-Category Matrix"

### Dashboard 4: Timeline
**Page: "Timeline"**

1. **Line Chart**
   - X-Axis: Publication Date
   - Y-Axis: Count of Articles
   - Line by Source
   - Title: "Publication Trends by Source"

2. **Slicer** (Top)
   - Field: Publication Date
   - Type: Between

## Step 5: Add Interactivity

### Cross-filtering
- Click on a bar in the "Source Distribution" chart to filter all other visuals
- Click on a slice in the "Articles by Source" pie to see related data

### Slicers
Add these slicers for filtering:
- **Date Range**: Publication Date (Between)
- **Source Filter**: News Source (Dropdown)
- **Category Filter**: Category (Dropdown)

## Step 6: Formatting & Styling

### Colors
```
CNN:      #E22828 (Red)
Hespress: #1F77B4 (Blue)
```

### Themes
- Use Power BI theme: **"Urbane"** or **"Classic Blue"**
- Set background: White
- Set font: Segoe UI, 11pt

### Number Formatting
- Article Count: Whole Number
- Dates: Short Date format (MM/DD/YYYY)
- Percentages: 2 decimal places

## Step 7: Publish to Power BI Service (Optional)

1. Click **Publish** (Home ribbon)
2. Select workspace
3. Click **Select**
4. Go to app.powerbi.com to view your dashboard
5. Set data refresh schedule (if needed)

## Step 8: Performance Optimization

### Create Aggregations (for large datasets)
1. Go to **Data** view
2. Select measure
3. Add **Quick Measure** for frequently used calculations

### Use Direct Query (Optional)
For real-time data:
1. Edit queries in Power Query
2. Change from Import to **DirectQuery** mode
3. Click **Close & Apply**

## Sample DAX Measures

```dax
// Total Articles
Total Articles = COUNTROWS(Articles)

// Articles This Month
Articles This Month = CALCULATE(
    [Total Articles],
    MONTH(Articles[publication_date]) = MONTH(TODAY())
)

// Average Articles per Source
Avg per Source = DIVIDE(
    [Total Articles],
    DISTINCTCOUNT(Articles[source])
)

// Trend (% change from previous month)
Trend = CALCULATE(
    [Total Articles] - [Previous Month Articles],
    [Total Articles]
)
```

## Troubleshooting

### Connection Issues
- **Error**: "Unable to connect to server"
  - Check SQL Server is running: `sqlcmd -S "DESKTOP-GSG7AD1\SQLEXPRESS"`
  - Verify database exists: `SQLCMD -Q "SELECT name FROM sys.databases"`

- **Error**: "Authentication failed"
  - Use Windows Authentication if available
  - Or use SQL login (sa / password)

### Performance Issues
- **Slow dashboard**: Switch from Import to DirectQuery for large tables
- **Memory usage high**: Reduce data refresh frequency

### Data Not Showing
- Click **Refresh** in Home ribbon
- Check Power Query data source connection
- Verify data exists in SQL Server

## Scheduling Data Refresh

1. In Power BI Service:
   - Click **...** (More options) → **Settings**
   - Go to **Dataset settings**
   - Expand **Scheduled refresh**
   - Set refresh frequency (Daily/Hourly)
   - Add email notifications

## Next Steps
- Create drill-through pages for detailed analysis
- Add R/Python visualizations for advanced analytics
- Set up alerts for significant changes
- Create mobile-optimized report layouts

## Support Resources
- Power BI Documentation: https://docs.microsoft.com/power-bi/
- DAX Function Reference: https://dax.guide/
- Community Forums: https://community.powerbi.com/
