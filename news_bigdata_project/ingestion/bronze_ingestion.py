import os
import sys
import json
from datetime import datetime
import pandas as pd

# Add scraping folder to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scraping'))

from hespress_scraper import scrape_hespress
from cnn_scraper import scrape_cnn

class BronzeLayer:
    """
    Bronze Layer: Raw data collection and storage
    Collects data from various sources and stores in CSV/JSON formats
    """
    
    def __init__(self, data_path='data/bronze'):
        self.data_path = data_path
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def collect_all_sources(self):
        """
        Collect data from all sources and save to bronze layer
        """
        print("=" * 60)
        print("BRONZE LAYER - Data Collection")
        print("=" * 60)
        
        all_data = []
        
        # Scrape Hespress
        print("\n[1/2] Scraping Hespress...")
        hespress_df = scrape_hespress()
        if not hespress_df.empty:
            all_data.append(hespress_df)
            self.save_bronze_data(hespress_df, 'hespress')
        
        # Scrape CNN
        print("[2/2] Scraping CNN...")
        cnn_df = scrape_cnn()
        if not cnn_df.empty:
            all_data.append(cnn_df)
            self.save_bronze_data(cnn_df, 'cnn')
        
        # Combine all data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            self.save_bronze_data(combined_df, 'all_sources')
            
            print("\n" + "=" * 60)
            print("SUMMARY")
            print("=" * 60)
            print(f"Total articles collected: {len(combined_df)}")
            print(f"Sources: {combined_df['source'].unique().tolist()}")
            print(f"Bronze data saved to: {self.data_path}")
            print("=" * 60)
            
            return combined_df
        else:
            print("\n[!] No data collected from any source")
            return pd.DataFrame()
    
    def save_bronze_data(self, df, source_name):
        """
        Save data in both CSV and JSON formats
        """
        if not os.path.exists(self.data_path):
            os.makedirs(self.data_path)
        
        # Save CSV
        csv_path = os.path.join(self.data_path, f'{source_name}.csv')
        df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"  ✓ CSV saved: {csv_path}")
        
        # Save JSON
        json_path = os.path.join(self.data_path, f'{source_name}.json')
        df.to_json(json_path, orient='records', force_ascii=False, indent=2)
        print(f"  ✓ JSON saved: {json_path}")
        
        # Save metadata
        metadata = {
            'source': source_name,
            'timestamp': self.timestamp,
            'record_count': len(df),
            'columns': df.columns.tolist(),
            'date_range': {
                'min': str(df['date'].min()) if 'date' in df.columns else 'N/A',
                'max': str(df['date'].max()) if 'date' in df.columns else 'N/A'
            }
        }
        meta_path = os.path.join(self.data_path, f'{source_name}_metadata.json')
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Metadata saved: {meta_path}")

if __name__ == "__main__":
    bronze = BronzeLayer()
    bronze.collect_all_sources()
