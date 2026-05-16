import pyodbc
import sys

def create_newsdb():
    """
    Create SQL Server database and tables for the news data warehouse
    """
    
    print("=" * 60)
    print("SQL SERVER - Database & Table Creation")
    print("=" * 60)
    
    # Connection parameters
    server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
    
    try:
        # Connect to SQL Server (master database)
        connection_string = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Trusted_Connection=yes;'
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        print(f"\n✓ Connected to SQL Server: {server}")
        
        # Create database
        print("\n[1/2] Creating database 'NewsDW'...")
        cursor.execute("DROP DATABASE IF EXISTS NewsDW")
        cursor.execute("CREATE DATABASE NewsDW")
        conn.commit()
        print("  ✓ Database 'NewsDW' created successfully")
        
        # Connect to the new database
        conn.close()
        
        db_connection_string = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database=NewsDW;Trusted_Connection=yes;'
        conn = pyodbc.connect(db_connection_string)
        cursor = conn.cursor()
        
        # Create Articles table
        print("\n[2/2] Creating table 'Articles'...")
        
        create_table_sql = """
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
        """
        
        cursor.execute(create_table_sql)
        conn.commit()
        print("  ✓ Table 'Articles' created successfully")
        
        # Create index on source and date for better query performance
        print("\n[3/3] Creating indexes...")
        cursor.execute("CREATE INDEX idx_source_date ON Articles(source, publication_date)")
        cursor.execute("CREATE INDEX idx_category ON Articles(category)")
        conn.commit()
        print("  ✓ Indexes created successfully")
        
        # Verify table structure
        print("\n" + "=" * 60)
        print("DATABASE STRUCTURE")
        print("=" * 60)
        print("\nDatabase: NewsDW")
        print("\nTable: Articles")
        print("Columns:")
        print("  - id (INT, Primary Key)")
        print("  - title (NVARCHAR(MAX))")
        print("  - author (NVARCHAR(200))")
        print("  - category (NVARCHAR(100))")
        print("  - content (NVARCHAR(MAX))")
        print("  - publication_date (DATETIME)")
        print("  - url (NVARCHAR(MAX))")
        print("  - source (NVARCHAR(100))")
        print("  - created_at (DATETIME)")
        print("  - updated_at (DATETIME)")
        
        print("\nIndexes:")
        print("  - idx_source_date (source, publication_date)")
        print("  - idx_category (category)")
        
        print("\n" + "=" * 60)
        print("✓ Database setup completed successfully!")
        print("=" * 60)
        
        conn.close()
        return True
        
    except pyodbc.Error as e:
        print(f"\n[ERROR] Database error: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] {e}")
        return False

def insert_sample_data():
    """
    Insert sample data into the Articles table
    """
    
    print("\n" + "=" * 60)
    print("Inserting sample data...")
    print("=" * 60)
    
    server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
    
    try:
        connection_string = f'Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database=NewsDW;Trusted_Connection=yes;'
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        
        # Sample articles
        sample_articles = [
            ("Breaking: Market Rally Continues", "John Doe", "Business", "Markets reached new highs today...", "2026-05-11", "https://example.com/1", "CNN"),
            ("Technology: AI Advances Rapidly", "Jane Smith", "Technology", "New AI models show promise...", "2026-05-11", "https://example.com/2", "Hespress"),
            ("Sports: Championship Game Tomorrow", "Mike Johnson", "Sports", "Teams prepare for final match...", "2026-05-10", "https://example.com/3", "CNN"),
        ]
        
        insert_sql = """
        INSERT INTO Articles (title, author, category, content, publication_date, url, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        cursor.executemany(insert_sql, sample_articles)
        conn.commit()
        
        print(f"✓ Inserted {len(sample_articles)} sample articles")
        
        # Verify insertion
        cursor.execute("SELECT COUNT(*) FROM Articles")
        count = cursor.fetchone()[0]
        print(f"✓ Total articles in database: {count}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to insert data: {e}")
        return False

if __name__ == "__main__":
    success = create_newsdb()
    
    if success:
        insert_sample_data()
    else:
        print("\n[!] Database creation failed. Check SQL Server connection.")
        sys.exit(1)
