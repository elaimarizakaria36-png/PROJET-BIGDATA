#!/usr/bin/env python3
"""
Simple test to debug ODBC connection issues
"""
import pyodbc
import sys

print("Python version:", sys.version)
print("Python architecture:", sys.maxsize > 2**32 and "64-bit" or "32-bit")
print()

# Test different connection string formats
test_cases = [
    {
        "name": "Format 1: With curly braces",
        "driver": "{ODBC Driver 17 for SQL Server}",
    },
    {
        "name": "Format 2: Without curly braces",
        "driver": "ODBC Driver 17 for SQL Server",
    },
    {
        "name": "Format 3: SQL Server Native Client",
        "driver": "SQL Server Native Client 11.0",
    },
    {
        "name": "Format 4: Simple SQL Server",
        "driver": "SQL Server",
    },
]

server = "DESKTOP-GSG7AD1\\SQLEXPRESS"
database = "JobMarketDW"

for test in test_cases:
    print(f"\n{'='*60}")
    print(f"Testing: {test['name']}")
    print(f"Driver: {test['driver']}")
    print(f"{'='*60}")
    
    try:
        conn_str = (
            f"Driver={test['driver']};"
            f"Server={server};"
            f"Database={database};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        print(f"Connection string: {conn_str}")
        
        conn = pyodbc.connect(conn_str, timeout=5)
        cursor = conn.cursor()
        
        # Try to query the Jobs table
        cursor.execute("SELECT COUNT(*) FROM Jobs")
        result = cursor.fetchone()[0]
        
        print(f"✅ SUCCESS! Found {result} job records in database")
        conn.close()
        break
    except pyodbc.Error as e:
        print(f"❌ FAILED: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

print(f"\n{'='*60}")
print("Test completed")
