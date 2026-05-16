#!/usr/bin/env python3
"""
Plateforme Big Data d'Analyse des Offres d'Emploi IT & AI
Medallion Architecture: Bronze → Silver → Gold → SQL Server
"""

import os
import sys
import time
import logging
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import pipeline modules
from scraping.indeed_scraper import scrape_indeed
from scraping.linkedin_scraper import scrape_linkedin
from scraping.rekrute_scraper import scrape_rekrute
from scraping.emploi_ma_scraper import scrape_emploi_ma
from transformation.silver_transformation import SilverLayer
from transformation.gold_transformation import GoldLayer
from warehouse.load_sqlserver import load_to_sqlserver

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class JobMarketPipeline:
    """Main pipeline orchestrator for job market analytics"""

    def __init__(self):
        self.start_time = None
        self.bronze_data_path = project_root / "data" / "bronze"
        self.silver_data_path = project_root / "data" / "silver"
        self.gold_data_path = project_root / "data" / "gold"

        # Ensure data directories exist
        for path in [self.bronze_data_path, self.silver_data_path, self.gold_data_path]:
            path.mkdir(parents=True, exist_ok=True)

    def print_header(self):
        """Print pipeline header"""
        header = """
╔══════════════════════════════════════════════════════════════╗
║              JOB MARKET BIG DATA ANALYTICS PLATFORM         ║
║          Medallion Architecture: Bronze → Silver → Gold      ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(header)

    def print_footer(self, execution_time):
        """Print pipeline completion footer"""
        footer = f"""
╔══════════════════════════════════════════════════════════════╗
║                     PIPELINE COMPLETED                       ║
║--------------------------------------------------------------║
║ Execution Time: {execution_time:.2f} seconds                 ║
║ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}    ║
║--------------------------------------------------------------║
║ Data Layers Created:                                        ║
║   ✓ Bronze (Raw Data)   → data/bronze/                     ║
║   ✓ Silver (Clean Data) → data/silver/                     ║
║   ✓ Gold (Analytics)    → data/gold/                       ║
║   ✓ SQL Server DW       → JobMarketDW database             ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(footer)

    def run_bronze_layer(self):
        """Execute Bronze layer: Web scraping"""
        print("\n[STEP 1/4] BRONZE LAYER - Web Scraping")
        print("-" * 50)

        print("Collecting job offers from multiple sources...")

        # Scrape all sources
        sources = [
            ("Indeed", scrape_indeed),
            ("LinkedIn", scrape_linkedin),
            ("Rekrute", scrape_rekrute),
            ("Emploi.ma", scrape_emploi_ma)
        ]

        total_jobs = 0
        for source_name, scraper_func in sources:
            try:
                print(f"\n[1/4] Scraping {source_name}...")
                jobs_count = scraper_func()
                print(f"✓ Scraped {jobs_count} jobs from {source_name}")
                total_jobs += jobs_count
            except Exception as e:
                logger.error(f"Error scraping {source_name}: {str(e)}")
                print(f"✗ Error scraping {source_name}: {str(e)}")

        print(f"\n✓ Total jobs collected: {total_jobs}")
        return total_jobs

    def run_silver_layer(self):
        """Execute Silver layer: Data cleaning and transformation"""
        print("\n[STEP 2/4] SILVER LAYER - Data Cleaning & NLP")
        print("-" * 50)

        try:
            silver = SilverLayer()
            cleaned_count = silver.process_all_sources()
            print(f"✓ Cleaned and processed {cleaned_count} job offers")
            return cleaned_count
        except Exception as e:
            logger.error(f"Error in Silver layer: {str(e)}")
            raise

    def run_gold_layer(self):
        """Execute Gold layer: Analytics and KPIs"""
        print("\n[STEP 3/4] GOLD LAYER - Analytics & KPIs")
        print("-" * 50)

        try:
            gold = GoldLayer()
            analytics_count = gold.generate_analytics()
            print(f"✓ Generated {analytics_count} analytics tables")
            return analytics_count
        except Exception as e:
            logger.error(f"Error in Gold layer: {str(e)}")
            raise

    def run_warehouse_layer(self):
        """Execute Warehouse layer: Load to SQL Server"""
        print("\n[STEP 4/4] WAREHOUSE LAYER - SQL Server Loading")
        print("-" * 50)

        try:
            loaded_count = load_to_sqlserver()
            print(f"✓ Loaded {loaded_count} records to SQL Server")
            return loaded_count
        except Exception as e:
            logger.error(f"Error loading to SQL Server: {str(e)}")
            raise

    def run_pipeline(self):
        """Execute the complete pipeline"""
        self.print_header()
        self.start_time = time.time()

        try:
            # Bronze Layer
            bronze_count = self.run_bronze_layer()

            # Silver Layer
            silver_count = self.run_silver_layer()

            # Gold Layer
            gold_count = self.run_gold_layer()

            # Warehouse Layer
            warehouse_count = self.run_warehouse_layer()

            # Calculate execution time
            execution_time = time.time() - self.start_time

            # Print completion summary
            self.print_footer(execution_time)

            logger.info(f"Pipeline completed successfully in {execution_time:.2f} seconds")
            logger.info(f"Bronze: {bronze_count}, Silver: {silver_count}, Gold: {gold_count}, Warehouse: {warehouse_count}")

        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            print(f"\n❌ Pipeline failed: {str(e)}")
            sys.exit(1)

def main():
    """Main entry point"""
    pipeline = JobMarketPipeline()
    pipeline.run_pipeline()

if __name__ == "__main__":
    main()