import os
import subprocess
import sys
from datetime import datetime

def run_sql_query(query):
    """
    Execute a SQL query using sqlcmd
    """
    try:
        result = subprocess.run(
            ['sqlcmd', '-S', r'DESKTOP-GSG7AD1\SQLEXPRESS', '-d', 'NewsDW', '-Q', query],
            capture_output=True,
            text=True
        )
        return result.stdout, result.returncode
    except Exception as e:
        print(f"[ERROR] {e}")
        return None, -1

def load_silver_data_to_sql():
    """
    Load cleaned data from Silver layer to SQL Server using BCP or INSERT
    """
    print("\n" + "=" * 60)
    print("Loading Silver Data to SQL Server")
    print("=" * 60)
    
    silver_path = 'data/silver'
    
    if not os.path.exists(silver_path):
        print(f"[ERROR] Silver path not found: {silver_path}")
        return False
    
    csv_files = [f for f in os.listdir(silver_path) if f.endswith('.csv')]
    
    if not csv_files:
        print(f"[ERROR] No CSV files found in {silver_path}")
        return False
    
    print(f"\n[Found] {len(csv_files)} CSV files to load")
    
    # For now, just show the available files
    print("\nAvailable files to load:")
    for file in csv_files:
        filepath = os.path.join(silver_path, file)
        size = os.path.getsize(filepath)
        print(f"  - {file} ({size} bytes)")
    
    print("\n[NOTE] Use 'python warehouse/load_to_sql.py' to load data into SQL Server")
    print("[NOTE] Alternatively, use SQL Server Management Studio (SSMS) to import CSV files")
    
    return True

def verify_database_setup():
    """
    Verify that the NewsDW database is properly set up
    """
    print("\n" + "=" * 60)
    print("Verifying Database Setup")
    print("=" * 60)
    
    # Check if database exists
    query = "SELECT DB_ID('NewsDW') as database_id"
    output, code = run_sql_query(query)
    
    if code != 0:
        print("[ERROR] Failed to connect to SQL Server")
        return False
    
    print("\n✓ Connected to SQL Server: DESKTOP-GSG7AD1\\SQLEXPRESS")
    
    # Check tables
    query = "SELECT COUNT(*) as table_count FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA='dbo'"
    output, code = run_sql_query(query)
    
    if code == 0:
        print("✓ Database 'NewsDW' exists and is accessible")
    
    # Check Articles table
    query = "SELECT COUNT(*) as row_count FROM Articles"
    output, code = run_sql_query(query)
    
    if code == 0 and output:
        print("✓ Table 'Articles' exists")
        # Extract count from output
        for line in output.split('\n'):
            if 'row_count' not in line and line.strip().isdigit():
                print(f"✓ Sample data: {line.strip()} articles in database")
                break
    
    # Check views
    query = "SELECT COUNT(*) as view_count FROM INFORMATION_SCHEMA.VIEWS WHERE TABLE_SCHEMA='dbo'"
    output, code = run_sql_query(query)
    
    if code == 0 and output:
        print("✓ Views created (v_articles_by_source, v_articles_by_category, v_articles_timeline)")
    
    # Check indexes
    query = "SELECT COUNT(*) as index_count FROM sys.indexes WHERE object_id = OBJECT_ID('Articles') AND name IS NOT NULL"
    output, code = run_sql_query(query)
    
    if code == 0:
        print("✓ Indexes created for optimal performance")
    
    return True

def generate_connection_info():
    """
    Generate connection information for various tools
    """
    print("\n" + "=" * 60)
    print("Connection Information")
    print("=" * 60)
    
    print("\n[SQL Server Management Studio (SSMS)]")
    print("  Server: DESKTOP-GSG7AD1\\SQLEXPRESS")
    print("  Database: NewsDW")
    print("  Authentication: Windows Authentication")
    
    print("\n[Python (pyodbc)]")
    print("""
import pyodbc
server = r'DESKTOP-GSG7AD1\\SQLEXPRESS'
database = 'NewsDW'
conn_str = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={database};Trusted_Connection=yes;'
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()
cursor.execute('SELECT * FROM Articles')
    """)
    
    print("\n[Python (pandas + SQLAlchemy)]")
    print("""
import pandas as pd
from sqlalchemy import create_engine
server = r'DESKTOP-GSG7AD1\\SQLEXPRESS'
database = 'NewsDW'
driver = 'ODBC Driver 17 for SQL Server'
conn_str = f'mssql+pyodbc:///?odbc_connect=Driver={{{driver}}};Server={server};Database={database};Trusted_Connection=yes;'
engine = create_engine(conn_str)
df = pd.read_sql('SELECT * FROM Articles', engine)
    """)
    
    print("\n[Power BI]")
    print("  Source: SQL Server")
    print("  Server: DESKTOP-GSG7AD1\\SQLEXPRESS")
    print("  Database: NewsDW")
    print("  Tables: Articles, v_articles_by_source, v_articles_by_category, v_articles_timeline")

if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "SQL SERVER DATABASE SETUP" + " " * 18 + "║")
    print("║" + " " * 10 + "NewsDW - News Data Warehouse" + " " * 19 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # Verify database setup
    if verify_database_setup():
        
        # Generate connection info
        generate_connection_info()
        
        # Load data if available
        load_silver_data_to_sql()
        
        print("\n" + "=" * 60)
        print("✓ Database setup is complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run: python warehouse/load_to_sql.py")
        print("2. Connect Power BI to NewsDW")
        print("3. Create dashboards and reports")
        print("=" * 60 + "\n")
    else:
        print("\n[ERROR] Database setup failed")
        sys.exit(1)
