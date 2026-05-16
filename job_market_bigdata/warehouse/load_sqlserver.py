#!/usr/bin/env python3
"""
SQL Server Data Warehouse Loading
Load cleaned job data into SQL Server database
"""

import pandas as pd
import pyodbc
import logging
from pathlib import Path
import os
from datetime import datetime

# Allow running this module directly by ensuring `job_market_bigdata` package root is on sys.path.
import sys
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


logger = logging.getLogger(__name__)

class SQLServerLoader:
    """Load data into SQL Server JobMarketDW database"""

    def __init__(self):
        self.connection_string = self._build_connection_string()
        self.table_name = "Jobs"
        # Expected columns in Jobs table. If table already exists from an older run,
        # we ensure required columns exist before inserting.
        self.required_columns = [
            'skills_extracted', 'top_keywords', 'language', 'description', 'url',
            'processed_date', 'data_quality_score'
        ]


    def _build_connection_string(self):
        """Build connection string for SQL Server"""
        # Try environment variables first (for Docker)
        server = os.getenv('SQL_SERVER', 'DESKTOP-GSG7AD1\\SQLEXPRESS')
        database = os.getenv('SQL_DATABASE', 'JobMarketDW')
        driver = os.getenv('SQL_DRIVER', '{ODBC Driver 17 for SQL Server}')

        # For local development with Windows Authentication
        if 'DESKTOP' in server or 'localhost' in server:
            connection_string = f"""
                DRIVER={driver};
                SERVER={server};
                DATABASE={database};
                Trusted_Connection=yes;
                TrustServerCertificate=yes;
            """
        else:
            # For Docker or other environments
            username = os.getenv('SQL_USERNAME', 'sa')
            password = os.getenv('SQL_PASSWORD', 'YourStrong!Passw0rd2024!')
            connection_string = f"""
                DRIVER={driver};
                SERVER={server};
                DATABASE={database};
                UID={username};
                PWD={password};
                TrustServerCertificate=yes;
            """

        return connection_string.strip()

    def test_connection(self):
        """Test database connection"""
        try:
            conn = pyodbc.connect(self.connection_string)
            conn.close()
            logger.info("Database connection successful")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False

    def create_table_if_not_exists(self):
        """Create Jobs table if it doesn't exist"""
        create_table_sql = """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Jobs' AND xtype='U')
        CREATE TABLE Jobs (
            id INT PRIMARY KEY IDENTITY(1,1),
            title NVARCHAR(MAX) NOT NULL,
            company NVARCHAR(255) NOT NULL,
            location NVARCHAR(255),
            salary NVARCHAR(100),
            contract_type NVARCHAR(100) NOT NULL,
            skills NVARCHAR(MAX),
            skills_extracted NVARCHAR(MAX),
            top_keywords NVARCHAR(MAX),
            language NVARCHAR(10),
            publication_date DATETIME,
            description NVARCHAR(MAX),
            source NVARCHAR(100) NOT NULL,
            url NVARCHAR(MAX) NOT NULL,
            processed_date DATETIME DEFAULT GETDATE(),
            data_quality_score NVARCHAR(20) DEFAULT 'High'
        )
        """

        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()
            cursor.execute(create_table_sql)
            conn.commit()
            conn.close()
            logger.info("Jobs table created or already exists")
        except Exception as e:
            logger.error(f"Error creating table: {str(e)}")
            raise

    def ensure_columns_exist(self):
        """Ensure required columns exist in Jobs table.

        Older runs may have created Jobs with a smaller schema; this method adds
        missing columns so inserts won't fail.
        """
        # Column definitions (SQL Server types)
        col_defs = {
            'skills_extracted': 'NVARCHAR(MAX)',
            'top_keywords': 'NVARCHAR(MAX)',
            'language': 'NVARCHAR(10)',
            'description': 'NVARCHAR(MAX)',
            'url': 'NVARCHAR(MAX)',
            'processed_date': 'DATETIME',
            'data_quality_score': "NVARCHAR(20) DEFAULT 'High'",
        }

        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='Jobs'")
            existing = {row[0] for row in cursor.fetchall()}

            for col, sql_type in col_defs.items():
                if col in existing:
                    continue
                # Add missing column
                alter_sql = f"ALTER TABLE Jobs ADD {col} {sql_type}" 
                cursor.execute(alter_sql)
                conn.commit()
                logger.info(f"Added missing column to Jobs: {col}")

            conn.close()
        except Exception as e:
            logger.error(f"Error ensuring columns exist: {str(e)}")
            raise


    def load_data_batch(self, df, batch_size=100):
        """Load data in batches to improve performance"""
        total_loaded = 0

        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            # Prepare insert statement
            insert_sql = """
            INSERT INTO Jobs (
                title, company, location, salary, contract_type,
                skills, skills_extracted, top_keywords, language,
                publication_date, description, source, url,
                processed_date, data_quality_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """

            # Process in batches
            for i in range(0, len(df), batch_size):
                batch_df = df.iloc[i:i+batch_size]

                # Convert batch to list of tuples
                batch_data = []
                for _, row in batch_df.iterrows():
                    # Handle date conversion
                    pub_date = None
                    if pd.notna(row.get('publication_date')):
                        try:
                            pub_date = pd.to_datetime(row['publication_date'])
                        except:
                            pub_date = datetime.now()

                    # Prepare row data
                    row_data = (
                        str(row.get('title', ''))[:500],  # Truncate title
                        str(row.get('company', ''))[:255],  # Truncate company
                        str(row.get('location', ''))[:255] if pd.notna(row.get('location')) else None,
                        str(row.get('salary', ''))[:100] if pd.notna(row.get('salary')) else None,
                        str(row.get('contract_type', 'CDI'))[:100],
                        str(row.get('skills', '')) if pd.notna(row.get('skills')) else None,
                        str(row.get('skills_extracted', '')) if pd.notna(row.get('skills_extracted')) else None,
                        str(row.get('top_keywords', '')) if pd.notna(row.get('top_keywords')) else None,
                        str(row.get('language', 'unknown'))[:10],
                        pub_date,
                        str(row.get('description', ''))[:4000] if pd.notna(row.get('description')) else None,  # Truncate description
                        str(row.get('source', ''))[:100],
                        str(row.get('url', ''))[:1000],  # Truncate URL
                        datetime.now(),
                        str(row.get('data_quality_score', 'High'))[:20]
                    )
                    batch_data.append(row_data)

                # Execute batch insert
                cursor.executemany(insert_sql, batch_data)
                conn.commit()

                batch_count = len(batch_data)
                total_loaded += batch_count
                logger.info(f"Loaded batch of {batch_count} records (total: {total_loaded})")

            conn.close()
            return total_loaded

        except Exception as e:
            logger.error(f"Error loading data batch: {str(e)}")
            raise

    def get_record_count(self):
        """Get total number of records in the table"""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM Jobs")
            count = cursor.fetchone()[0]

            conn.close()
            return count

        except Exception as e:
            logger.error(f"Error getting record count: {str(e)}")
            return 0

    def get_summary_stats(self):
        """Get summary statistics from the database"""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            # Jobs by source
            cursor.execute("""
                SELECT source, COUNT(*) as count
                FROM Jobs
                GROUP BY source
                ORDER BY count DESC
            """)
            source_stats = cursor.fetchall()

            # Total companies
            cursor.execute("SELECT COUNT(DISTINCT company) FROM Jobs")
            total_companies = cursor.fetchone()[0]

            # Total records
            cursor.execute("SELECT COUNT(*) FROM Jobs")
            total_records = cursor.fetchone()[0]

            conn.close()

            return {
                'total_records': total_records,
                'total_companies': total_companies,
                'source_breakdown': source_stats
            }

        except Exception as e:
            logger.error(f"Error getting summary stats: {str(e)}")
            return {}

def load_to_sqlserver():
    """Main function to load data to SQL Server"""
    logger.info("Starting SQL Server data loading...")

    loader = SQLServerLoader()

    # Test connection
    if not loader.test_connection():
        logger.error("Cannot connect to SQL Server. Please check connection settings.")
        return 0

    print("✓ Connected to SQL Server")

    # Create table if needed
    try:
        loader.create_table_if_not_exists()
        # Ensure columns exist for newer pipeline versions
        loader.ensure_columns_exist()
        print("✓ Jobs table ready (schema ensured)")
    except Exception as e:
        logger.error(f"Failed to prepare Jobs table schema: {str(e)}")
        return 0


    # Load data from silver layer
    silver_path = Path(__file__).parent.parent / "data" / "silver"
    csv_file = silver_path / "all_sources_cleaned.csv"

    if not csv_file.exists():
        logger.error(f"Silver layer data not found: {csv_file}")
        return 0

    try:
        # Load data
        df = pd.read_csv(csv_file, encoding='utf-8-sig')
        logger.info(f"Loaded {len(df)} records from silver layer")

        # Load to SQL Server
        loaded_count = loader.load_data_batch(df)
        print(f"✓ Loaded {loaded_count} records to SQL Server")

        # Get final stats
        final_count = loader.get_record_count()
        stats = loader.get_summary_stats()

        print(f"✓ Total records in database: {final_count}")
        print("✓ Records by source:")
        for source, count in stats.get('source_breakdown', []):
            print(f"  - {source}: {count}")

        logger.info(f"SQL Server loading complete: {loaded_count} records loaded")
        return loaded_count

    except Exception as e:
        logger.error(f"Error during data loading: {str(e)}")
        return 0

if __name__ == "__main__":
    load_to_sqlserver()