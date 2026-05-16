import pyodbc
import sys

def test_sql_server_connection():
    """
    Test connection to SQL Server NewsDW database
    """
    print("=" * 60)
    print("TESTING SQL SERVER CONNECTION")
    print("=" * 60)

    # Connection parameters
    server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
    database = 'NewsDW'

    try:
        # Connection string
        connection_string = f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

        print(f"\n[Connecting to] {server}\\{database}")

        # Establish connection
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print("✓ Connection successful!")

        # Test query - get database info
        cursor.execute("SELECT DB_NAME() as current_db, @@VERSION as sql_version")
        row = cursor.fetchone()

        print(f"✓ Database: {row.current_db}")
        print(f"✓ SQL Server Version: {row.sql_version[:50]}...")

        # Test query - count articles
        cursor.execute("SELECT COUNT(*) as article_count FROM Articles")
        count = cursor.fetchone()[0]

        print(f"✓ Articles in database: {count}")

        # Test query - get sources
        cursor.execute("SELECT DISTINCT source FROM Articles")
        sources = cursor.fetchall()

        if sources:
            source_list = [s[0] for s in sources]
            print(f"✓ Sources: {', '.join(source_list)}")
        else:
            print("✓ No articles found (database is empty)")

        # Close connection
        conn.close()

        print("\n" + "=" * 60)
        print("✓ SQL Server connection test PASSED")
        print("=" * 60)

        return True

    except pyodbc.Error as e:
        print(f"\n[ERROR] SQL Server connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure SQL Server is running")
        print("2. Check server name: DESKTOP-GSG7AD1\\SQLEXPRESS")
        print("3. Verify database 'NewsDW' exists")
        print("4. Check Windows Authentication")
        return False

    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        return False

def get_connection_string():
    """
    Return the connection string for SQL Server
    """
    server = r'DESKTOP-GSG7AD1\SQLEXPRESS'
    database = 'NewsDW'
    return f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

def get_connection():
    """
    Return a pyodbc connection object
    """
    try:
        conn = pyodbc.connect(get_connection_string())
        return conn
    except Exception as e:
        print(f"[ERROR] Failed to connect: {e}")
        return None

if __name__ == "__main__":
    success = test_sql_server_connection()

    if success:
        print("\n[INFO] Connection string for other scripts:")
        print(f"'{get_connection_string()}'")
    else:
        sys.exit(1)