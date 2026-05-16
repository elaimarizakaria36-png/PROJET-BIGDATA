import pandas as pd
import os
from datetime import datetime

class GoldLayer:
    """
    Gold Layer: Analytics-ready data
    Aggregates cleaned data from Silver layer for dashboards and analysis
    """
    
    def __init__(self, silver_path='data/silver', gold_path='data/gold'):
        self.silver_path = silver_path
        self.gold_path = gold_path
        
    def create_analytics_tables(self):
        """
        Load silver data and create aggregated tables for analysis
        """
        print("=" * 60)
        print("GOLD LAYER - Analytics Tables Creation")
        print("=" * 60)
        
        # Load all cleaned data
        silver_files = sorted([f for f in os.listdir(self.silver_path) if f.endswith('.csv') and 'all_sources' in f])
        
        if not silver_files:
            print("[!] No cleaned data found in silver layer")
            return
        
        # Load the most recent combined cleaned data file
        silver_file = silver_files[-1]
        df = pd.read_csv(os.path.join(self.silver_path, silver_file))
        
        print(f"\n[Loaded] {len(df)} articles from silver layer ({silver_file})\n")
        
        # Create various analytics tables
        
        # 1. Articles by Source
        print("[1/5] Creating: Articles by Source...")
        articles_by_source = df.groupby('source').agg({
            'title': 'count',
            'date': 'max'
        }).rename(columns={'title': 'article_count', 'date': 'last_updated'}).reset_index()
        self.save_gold_data(articles_by_source, 'articles_by_source')
        
        # 2. Articles by Category
        print("[2/5] Creating: Articles by Category...")
        articles_by_category = df.groupby('category').agg({
            'title': 'count',
            'source': lambda x: ', '.join(x.unique())
        }).rename(columns={'title': 'article_count', 'source': 'sources'}).reset_index()
        articles_by_category = articles_by_category.sort_values('article_count', ascending=False)
        self.save_gold_data(articles_by_category, 'articles_by_category')
        
        # 3. Articles Timeline (by date)
        print("[3/5] Creating: Articles Timeline...")
        articles_timeline = df.groupby('date').agg({
            'title': 'count',
            'source': lambda x: ', '.join(x.unique())
        }).rename(columns={'title': 'article_count', 'source': 'sources'}).reset_index()
        articles_timeline = articles_timeline.sort_values('date')
        self.save_gold_data(articles_timeline, 'articles_timeline')
        
        # 4. Top Authors
        print("[4/5] Creating: Top Authors...")
        top_authors = df.groupby('author').agg({
            'title': 'count',
            'source': 'first'
        }).rename(columns={'title': 'article_count'}).reset_index()
        top_authors = top_authors.sort_values('article_count', ascending=False).head(20)
        self.save_gold_data(top_authors, 'top_authors')
        
        # 5. Source-Category Matrix
        print("[5/5] Creating: Source-Category Matrix...")
        source_category = pd.crosstab(df['source'], df['category'], margins=False)
        source_category.index.name = 'source'
        self.save_gold_data(source_category, 'source_category_matrix', preserve_index=True)
        
        # Summary statistics
        print("\n" + "=" * 60)
        print("SUMMARY - Gold Layer Statistics")
        print("=" * 60)
        print(f"Total articles analyzed: {len(df)}")
        print(f"Sources: {df['source'].nunique()}")
        print(f"Categories: {df['category'].nunique()}")
        print(f"Authors: {df['author'].nunique()}")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"\nGold data saved to: {self.gold_path}")
        print("=" * 60)
    
    def save_gold_data(self, df, table_name, preserve_index=False):
        """
        Save analytics table in CSV and Parquet formats
        """
        if not os.path.exists(self.gold_path):
            os.makedirs(self.gold_path)
        
        if preserve_index and df.index.name is not None:
            df_to_save = df.reset_index()
        elif preserve_index and df.index.name is None:
            df_to_save = df.reset_index().rename(columns={'index': 'index'})
        else:
            df_to_save = df.copy()
        
        # Save as CSV
        csv_path = os.path.join(self.gold_path, f'{table_name}.csv')
        df_to_save.to_csv(csv_path, index=False, encoding='utf-8')
        
        # Save as Parquet
        parquet_path = os.path.join(self.gold_path, f'{table_name}.parquet')
        df_to_save.to_parquet(parquet_path, index=False)
        
        print(f"  ✓ {table_name} saved")

if __name__ == "__main__":
    gold = GoldLayer()
    gold.create_analytics_tables()
