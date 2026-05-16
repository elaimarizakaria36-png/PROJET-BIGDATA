import pandas as pd
import os
from datetime import datetime

from utils.nlp_utils import clean_html, detect_language, extract_top_keywords

def clean_hespress_data():
    """
    Silver Layer: Clean Hespress data from Bronze layer
    """
    print("\n[SILVER] Cleaning Hespress data...")
    
    # Load bronze data
    bronze_file = "../data/bronze/hespress.csv"
    
    if not os.path.exists(bronze_file):
        print(f"[ERROR] File not found: {bronze_file}")
        return
    
    df = pd.read_csv(bronze_file, encoding='utf-8')
    print(f"  Loaded {len(df)} articles")
    
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    print(f"  Duplicates removed")
    
    # Clean HTML from text fields
    for col in ['title', 'author', 'category', 'content', 'source']:
        if col in df.columns:
            df[col] = df[col].astype(str).apply(clean_html)
    
    # Normalize text to lowercase and strip whitespace
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip().str.lower()
    
    # Standardize date format
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    # Detect language and extract keywords
    df['language'] = df.apply(
        lambda row: detect_language(row['content'] if row.get('content') else row.get('title', '')), axis=1
    )
    df['keywords'] = df['content'].apply(
        lambda text: ', '.join(extract_top_keywords(text, top_n=5)) if pd.notna(text) else ''
    )
    
    # Save cleaned data
    output_file = "../data/silver/clean_hespress.csv"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"  ✓ Saved {len(df)} cleaned articles to {output_file}")
    
    return df

def clean_cnn_data():
    """
    Silver Layer: Clean CNN data from Bronze layer
    """
    print("\n[SILVER] Cleaning CNN data...")
    
    # Load bronze data
    bronze_file = "../data/bronze/cnn.csv"
    
    if not os.path.exists(bronze_file):
        print(f"[ERROR] File not found: {bronze_file}")
        return
    
    df = pd.read_csv(bronze_file, encoding='utf-8')
    print(f"  Loaded {len(df)} articles")
    
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    print(f"  Duplicates removed")
    
    # Clean HTML from text fields
    for col in ['title', 'author', 'category', 'content', 'source']:
        if col in df.columns:
            df[col] = df[col].astype(str).apply(clean_html)
    
    # Normalize text to lowercase and strip whitespace
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip().str.lower()
    
    # Standardize date format
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    # Detect language and extract keywords
    df['language'] = df.apply(
        lambda row: detect_language(row['content'] if row.get('content') else row.get('title', '')), axis=1
    )
    df['keywords'] = df['content'].apply(
        lambda text: ', '.join(extract_top_keywords(text, top_n=5)) if pd.notna(text) else ''
    )
    
    # Save cleaned data
    output_file = "../data/silver/clean_cnn.csv"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"  ✓ Saved {len(df)} cleaned articles to {output_file}")
    
    return df

def clean_all_sources():
    """
    Silver Layer: Combine and clean all sources
    """
    print("\n[SILVER] Processing all sources...")
    
    dfs = []
    
    # Clean Hespress
    hespress_df = clean_hespress_data()
    if hespress_df is not None:
        dfs.append(hespress_df)
    
    # Clean CNN
    cnn_df = clean_cnn_data()
    if cnn_df is not None:
        dfs.append(cnn_df)
    
    if dfs:
        # Combine all cleaned data
        combined_df = pd.concat(dfs, ignore_index=True)
        combined_df = combined_df.drop_duplicates()
        
        output_file = "../data/silver/clean_all_sources.csv"
        combined_df.to_csv(output_file, index=False, encoding='utf-8')
        
        print(f"\n✓ Combined {len(combined_df)} articles from all sources")
        print(f"✓ Saved to {output_file}")
        
        return combined_df
    
    return pd.DataFrame()

if __name__ == "__main__":
    print("=" * 60)
    print("SILVER LAYER - Data Cleaning")
    print("=" * 60)
    
    clean_all_sources()
    
    print("\n" + "=" * 60)
    print("Silver layer processing complete!")
    print("=" * 60)
