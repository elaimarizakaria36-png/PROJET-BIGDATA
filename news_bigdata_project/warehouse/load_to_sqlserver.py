import pandas as pd
import pyodbc
import os
from datetime import datetime
import sys

def load_data_to_sqlserver():
    """
    Load cleaned data from Silver layer to SQL Server Articles table
    """
    print("=" * 60)
    print("LOADING DATA TO SQL SERVER")
    print("=" * 60)

    # Connection parameters (supports local environment and Docker)
    server = os.environ.get('SQL_SERVER', r'DESKTOP-GSG7AD1\SQLEXPRESS')
    database = os.environ.get('SQL_DATABASE', 'NewsDW')
    user = os.environ.get('SQL_USER')
    password = os.environ.get('SQL_PASSWORD')

    try:
        if user and password:
            connection_string = (
                f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};'
                f'UID={user};PWD={password};'
            )
        else:
            connection_string = f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print(f"\n✓ Connected to {server}\\{database}")

        # Check if Silver data exists - use proper path resolution
        silver_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'silver')
        if not os.path.exists(silver_path):
            print(f"[ERROR] Silver data path not found: {silver_path}")
            return False

        csv_files = [f for f in os.listdir(silver_path) if f.endswith('.csv') and 'cleaned' in f]

        if not csv_files:
            # If no 'cleaned' files, look for regular CSV files
            csv_files = [f for f in os.listdir(silver_path) if f.endswith('.csv')]
            print(f"[ERROR] No cleaned CSV files found in {silver_path}")
            print("Run Silver layer transformation first:")
            print("python transformation/silver_cleaning.py")
            return False

        print(f"\n[Found] {len(csv_files)} cleaned CSV files to load:")
        for file in csv_files:
            print(f"  - {file}")

        total_inserted = 0

        # Load each CSV file
        for filename in csv_files:
            filepath = os.path.join(silver_path, filename)
            print(f"\n[Loading] {filename}...")

            try:
                # Read CSV
                df = pd.read_csv(filepath, encoding='utf-8')
                print(f"  Loaded {len(df)} records")

                # Insert data
                inserted = insert_dataframe_to_sql(df, cursor, conn)
                total_inserted += inserted

                print(f"  ✓ Inserted {inserted} articles")

            except Exception as e:
                print(f"  [ERROR] Failed to load {filename}: {e}")
                continue

        # Get final count
        cursor.execute("SELECT COUNT(*) FROM Articles")
        final_count = cursor.fetchone()[0]

        print("\n" + "=" * 60)
        print("LOAD SUMMARY")
        print("=" * 60)
        print(f"✓ Records processed: {total_inserted}")
        print(f"✓ Total articles in database: {final_count}")

        # Show sources distribution
        cursor.execute("""
            SELECT source, COUNT(*) as count
            FROM Articles
            GROUP BY source
            ORDER BY count DESC
        """)
        sources = cursor.fetchall()

        if sources:
            print("\nArticles by source:")
            for source, count in sources:
                print(f"  - {source}: {count}")

        conn.close()

        print("\n" + "=" * 60)
        print("✓ Data loading completed successfully!")
        print("=" * 60)

        return True

    except pyodbc.Error as e:
        print(f"\n[ERROR] Database connection failed: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        return False

def insert_dataframe_to_sql(df, cursor, conn):
    """
    Insert DataFrame rows into Articles table
    """
    inserted_count = 0

    for index, row in df.iterrows():
        try:
            # Prepare data with proper types
            title = str(row.get('title', '')).strip()
            author = str(row.get('author', '')).strip() if pd.notna(row.get('author')) else None
            category = str(row.get('category', '')).strip() if pd.notna(row.get('category')) else None
            content = str(row.get('content', '')).strip() if pd.notna(row.get('content')) else None
            url = str(row.get('url', '')).strip() if pd.notna(row.get('url')) else None
            source = str(row.get('source', '')).strip()

            # Handle date
            publication_date = None
            if pd.notna(row.get('date')):
                try:
                    # Try to parse the date
                    date_str = str(row.get('date')).strip()
                    if date_str and date_str != '':
                        publication_date = pd.to_datetime(date_str).strftime('%Y-%m-%d')
                except:
                    publication_date = None

            # Insert query
            insert_query = """
            INSERT INTO Articles (
                title, author, category, content,
                publication_date, url, source
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(insert_query, (
                title, author, category, content,
                publication_date, url, source
            ))

            inserted_count += 1

        except Exception as e:
            print(f"  [WARNING] Failed to insert row {index}: {e}")
            continue

    # Commit the batch
    conn.commit()

    return inserted_count

def clear_table():
    """
    Clear all data from Articles table (optional)
    """
    print("\n[WARNING] This will delete all data from Articles table!")
    response = input("Continue? (yes/no): ")

    if response.lower() == 'yes':
        try:
            connection_string = f'DRIVER={{SQL Server}};SERVER={r"DESKTOP-GSG7AD1\SQLEXPRESS"};DATABASE=NewsDW;Trusted_Connection=yes;'
            conn = pyodbc.connect(connection_string)
            cursor = conn.cursor()

            cursor.execute("DELETE FROM Articles")
            conn.commit()

            print("✓ All data cleared from Articles table")

            conn.close()
        except Exception as e:
            print(f"[ERROR] Failed to clear table: {e}")
    else:
        print("Operation cancelled")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--clear':
        clear_table()
    else:
        load_data_to_sqlserver()