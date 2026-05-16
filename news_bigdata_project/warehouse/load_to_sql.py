import pandas as pd
import pyodbc
import os

def load_silver_to_sql_server(source='all'):
    """
    Load cleaned data from Silver layer to SQL Server
    
    Parameters:
    source: 'hespress', 'cnn', or 'all'
    """
    
    print("=" * 60)
    print("LOADING DATA TO SQL SERVER")
    print("=" * 60)
    
    server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
    database = 'NewsDW'
    
    try:
        # Connect to database
        connection_string = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={database};Trusted_Connection=yes;'
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        print(f"\n✓ Connected to {server}\\{database}")
        
        # Determine which files to load
        if source == 'hespress':
            files = ['clean_hespress.csv']
        elif source == 'cnn':
            files = ['clean_cnn.csv']
        else:
            files = ['clean_hespress.csv', 'clean_cnn.csv']
        
        total_inserted = 0
        
        for filename in files:
            filepath = os.path.join('../data/silver', filename)
            
            if not os.path.exists(filepath):
                print(f"\n[SKIP] File not found: {filepath}")
                continue
            
            print(f"\n[Loading] {filename}...")
            
            # Read CSV
            df = pd.read_csv(filepath, encoding='utf-8')
            print(f"  Loaded {len(df)} records")
            
            # Prepare data
            insert_sql = """
            INSERT INTO Articles (title, author, category, content, publication_date, url, source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            
            # Convert dataframe to tuples
            data_tuples = []
            for _, row in df.iterrows():
                data_tuples.append((
                    str(row.get('title', '')),
                    str(row.get('author', '')),
                    str(row.get('category', '')),
                    str(row.get('content', '')),
                    row.get('date', None),
                    str(row.get('url', '')),
                    str(row.get('source', ''))
                ))
            
            # Insert data
            cursor.executemany(insert_sql, data_tuples)
            conn.commit()
            
            inserted = len(data_tuples)
            total_inserted += inserted
            print(f"  ✓ Inserted {inserted} articles")
        
        # Get summary statistics
        cursor.execute("SELECT COUNT(*) FROM Articles")
        total_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT source, COUNT(*) as count FROM Articles GROUP BY source")
        source_counts = cursor.fetchall()
        
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"✓ Total articles loaded: {total_inserted}")
        print(f"✓ Total articles in database: {total_count}")
        print("\nArticles by source:")
        for src, count in source_counts:
            print(f"  - {src}: {count}")
        
        print("=" * 60)
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Failed to load data: {e}")
        return False

if __name__ == "__main__":
    load_silver_to_sql_server('all')
