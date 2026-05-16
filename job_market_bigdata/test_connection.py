#!/usr/bin/env python3
"""Test different connection strings"""
import pyodbc
import os

# Test 1: Simple connection string
print("Test 1: Simple connection with Trusted_Connection")
try:
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=DESKTOP-GSG7AD1\\SQLEXPRESS;'
        'DATABASE=JobMarketDW;'
        'Trusted_Connection=yes;'
    )
    print('✅ SUCCESS with simple connection')
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM Jobs')
    count = cursor.fetchone()[0]
    print(f'Jobs in database: {count}')
    conn.close()
except Exception as e:
    print(f'❌ FAILED: {e}')

# Test 2: With TrustServerCertificate
print("\nTest 2: With TrustServerCertificate")
try:
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=DESKTOP-GSG7AD1\\SQLEXPRESS;'
        'DATABASE=JobMarketDW;'
        'Trusted_Connection=yes;'
        'TrustServerCertificate=yes;'
    )
    print('✅ SUCCESS with TrustServerCertificate')
    conn.close()
except Exception as e:
    print(f'❌ FAILED: {e}')

# Test 3: Using localhost
print("\nTest 3: Using localhost")
try:
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 17 for SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=JobMarketDW;'
        'Trusted_Connection=yes;'
    )
    print('✅ SUCCESS with localhost')
    conn.close()
except Exception as e:
    print(f'❌ FAILED: {e}')

# Test 4: Check what get_database_connection does
print("\nTest 4: Simulating frontend get_database_connection")
try:
    DB_CONFIG = {
        'server': 'DESKTOP-GSG7AD1\\SQLEXPRESS',
        'database': 'JobMarketDW',
        'username': None,
        'password': None,
        'driver': '{ODBC Driver 17 for SQL Server}',
        'trusted_connection': True
    }
    
    if DB_CONFIG.get('trusted_connection', False):
        conn_str = (
            f"DRIVER={DB_CONFIG['driver']};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
    else:
        conn_str = (
            f"DRIVER={DB_CONFIG['driver']};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
            "TrustServerCertificate=yes;"
        )
    
    print(f"Connection string: {conn_str}")
    conn = pyodbc.connect(conn_str)
    print('✅ SUCCESS with frontend config')
    conn.close()
except Exception as e:
    print(f'❌ FAILED: {e}')
