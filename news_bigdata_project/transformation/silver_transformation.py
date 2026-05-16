import pandas as pd
import os
from datetime import datetime
import re

from utils.data_quality import apply_quality_standards
from utils.nlp_utils import clean_html, detect_language, extract_top_keywords

class SilverLayer:
    """
    Silver Layer: Data cleaning and transformation
    Cleans raw data from Bronze layer and prepares it for analysis
    """
    
    def __init__(self, bronze_path='data/bronze', silver_path='data/silver'):
        self.bronze_path = bronze_path
        self.silver_path = silver_path
        
    def transform_all_sources(self):
        """
        Load data from bronze layer, clean it, and save to silver layer
        """
        print("=" * 60)
        print("SILVER LAYER - Data Cleaning & Transformation")
        print("=" * 60)
        
        all_silver_data = []
        
        # Process each bronze file
        bronze_files = [f for f in os.listdir(self.bronze_path) if f.endswith('.csv')]
        
        for file in bronze_files:
            if 'metadata' not in file and 'all_sources' not in file:
                print(f"\n[Processing] {file}")
                
                # Load bronze data
                bronze_df = pd.read_csv(os.path.join(self.bronze_path, file))
                
                # Clean the data
                silver_df = self.clean_data(bronze_df)
                
                # Validate the cleaned data against quality rules
                silver_df = self.validate_data(silver_df, file.replace('.csv', ''))
                
                # Save to silver layer
                self.save_silver_data(silver_df, file.replace('.csv', ''))
                
                all_silver_data.append(silver_df)
        
        # Combine all cleaned data
        if all_silver_data:
            combined_silver = pd.concat(all_silver_data, ignore_index=True)
            combined_silver = self.validate_data(combined_silver, 'all_sources_cleaned')
            self.save_silver_data(combined_silver, 'all_sources_cleaned')
            
            print("\n" + "=" * 60)
            print("SUMMARY")
            print("=" * 60)
            print(f"Total cleaned articles: {len(combined_silver)}")
            print(f"Duplicates removed: {len(combined_silver) - len(combined_silver.drop_duplicates())}")
            print(f"Missing values handled")
            print(f"Silver data saved to: {self.silver_path}")
            print("=" * 60)
            
            return combined_silver
        else:
            print("[!] No data found in bronze layer")
            return pd.DataFrame()
    
    def clean_data(self, df):
        """
        Apply cleaning transformations to the data
        """
        df = df.copy()
        
        # 1. Remove duplicates
        df = df.drop_duplicates()
        
        # 2. Handle missing values
        df = df.fillna({
            'title': 'Unknown',
            'author': 'Anonymous',
            'category': 'Uncategorized',
            'content': '',
            'url': '',
            'date': datetime.now().strftime("%Y-%m-%d")
        })
        
        # 3. Clean HTML from text fields
        for col in ['title', 'author', 'category', 'content', 'source']:
            if col in df.columns:
                df[col] = df[col].astype(str).apply(clean_html)
        
        # 4. Normalize text fields
        for col in ['title', 'author', 'category', 'content']:
            if col in df.columns:
                df[col] = df[col].str.strip().str.lower()

        # 5. Detect language and extract keywords
        df['language'] = df.apply(
            lambda row: detect_language(row['content'] if row.get('content') else row.get('title', '')), axis=1
        )
        df['keywords'] = df['content'].apply(
            lambda text: ', '.join(extract_top_keywords(text, top_n=7)) if pd.notna(text) else ''
        )
        
        # 4. Clean URLs
        df['url'] = df['url'].apply(self._clean_url)
        
        # 5. Standardize date format
        df['date'] = df['date'].apply(self._standardize_date)
        
        # 6. Add processing metadata
        df['cleaned_at'] = datetime.now().isoformat()
        df['source'] = df['source'].fillna('Unknown').str.lower()
        
        return df
    
    def validate_data(self, df, source_name):
        """
        Validate cleaned data using configurable quality rules
        """
        print(f"  [Quality] Validating {source_name} data...")
        validated_df = apply_quality_standards(df)
        print(f"  ✓ Quality validation complete: {len(validated_df)} records retained")
        return validated_df
    
    def _clean_url(self, url):
        """Clean and validate URL"""
        if pd.isna(url) or url == '':
            return ''
        
        url = str(url).strip()
        
        # Add protocol if missing
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        return url
    
    def _standardize_date(self, date_str):
        """Standardize date format to YYYY-MM-DD"""
        if pd.isna(date_str) or date_str == '':
            return datetime.now().strftime("%Y-%m-%d")
        
        try:
            # Try parsing common date formats
            date_str = str(date_str).strip()
            
            # Already in correct format
            if len(date_str) == 10 and date_str[4] == '-' and date_str[7] == '-':
                return date_str
            
            # Try parsing various formats
            for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d', '%d-%m-%Y', '%m-%d-%Y']:
                try:
                    return pd.to_datetime(date_str, format=fmt).strftime("%Y-%m-%d")
                except:
                    continue
            
            # Fallback: try pandas parser
            return pd.to_datetime(date_str).strftime("%Y-%m-%d")
        
        except:
            return datetime.now().strftime("%Y-%m-%d")
    
    def save_silver_data(self, df, source_name):
        """
        Save cleaned data in CSV and Parquet formats
        """
        if not os.path.exists(self.silver_path):
            os.makedirs(self.silver_path)
        
        # Save as CSV
        csv_path = os.path.join(self.silver_path, f'{source_name}.csv')
        df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"  ✓ Cleaned CSV saved: {csv_path}")
        
        # Save as Parquet (more efficient for large datasets)
        parquet_path = os.path.join(self.silver_path, f'{source_name}.parquet')
        df.to_parquet(parquet_path, index=False)
        print(f"  ✓ Parquet saved: {parquet_path}")

if __name__ == "__main__":
    silver = SilverLayer()
    silver.transform_all_sources()
