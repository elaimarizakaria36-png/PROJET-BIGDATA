import sys
import os
from datetime import datetime

# Add paths for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ingestion'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'transformation'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'warehouse'))

from ingestion.bronze_ingestion import BronzeLayer
from transformation.silver_transformation import SilverLayer
from warehouse.gold_analytics import GoldLayer
from warehouse.load_to_sqlserver import load_data_to_sqlserver

def main():
    """
    Main orchestration script for the complete data pipeline
    Executes: Bronze → Silver → Gold layers
    """
    
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "NEWS BIG DATA PIPELINE" + " " * 21 + "║")
    print("║" + " " * 10 + "Medallion Architecture: Bronze → Silver → Gold" + " " * 2 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    start_time = datetime.now()
    
    try:
        # =====================
        # BRONZE LAYER
        # =====================
        print("\n[STEP 1/3] BRONZE LAYER - Web Scraping")
        print("-" * 60)
        bronze = BronzeLayer()
        bronze_data = bronze.collect_all_sources()
        
        if bronze_data.empty:
            print("\n[ERROR] No data collected in Bronze layer")
            return
        
        # =====================
        # SILVER LAYER
        # =====================
        print("\n[STEP 2/3] SILVER LAYER - Data Cleaning & Quality Validation")
        print("-" * 60)
        silver = SilverLayer()
        silver_data = silver.transform_all_sources()
        
        if silver_data.empty:
            print("\n[ERROR] No data transformed in Silver layer")
            return
        
        # =====================
        # GOLD LAYER
        # =====================
        print("\n[STEP 3/3] GOLD LAYER - Analytics")
        print("-" * 60)
        gold = GoldLayer()
        gold.create_analytics_tables()
        
        # =====================
        # SQL SERVER LOAD
        # =====================
        print("\n[STEP 4/4] LOAD LAYER - SQL Server")
        print("-" * 60)
        load_data_to_sqlserver()
        
        # =====================
        # SUMMARY
        # =====================
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("\n")
        print("╔" + "=" * 58 + "╗")
        print("║" + " " * 20 + "PIPELINE COMPLETED" + " " * 20 + "║")
        print("║" + "-" * 58 + "║")
        print(f"║ Execution Time: {duration:.2f} seconds" + " " * 27 + "║")
        print(f"║ Timestamp: {start_time.strftime('%Y-%m-%d %H:%M:%S')}" + " " * 25 + "║")
        print("║" + "-" * 58 + "║")
        print("║ Data Layers Created:                                  ║")
        print("║   ✓ Bronze (Raw Data)   → data/bronze/               ║")
        print("║   ✓ Silver (Clean Data) → data/silver/               ║")
        print("║   ✓ Gold (Analytics)    → data/gold/                 ║")
        print("╚" + "=" * 58 + "╝")
        print()
        
    except Exception as e:
        print(f"\n[ERROR] Pipeline execution failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()