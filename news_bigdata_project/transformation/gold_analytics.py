import pandas as pd
import os
from datetime import datetime
from collections import Counter
import re

def analyze_hespress():
    """
    Gold Layer: Generate analytics for Hespress data
    """
    print("\n[GOLD] Analyzing Hespress data...")
    
    silver_file = "../data/silver/clean_hespress.csv"
    
    if not os.path.exists(silver_file):
        print(f"[ERROR] File not found: {silver_file}")
        return None
    
    df = pd.read_csv(silver_file, encoding='utf-8')
    
    # Article count
    nb_articles = len(df)
    print(f"  Total articles: {nb_articles}")
    
    # Top words from titles
    all_titles = ' '.join(df['title'].fillna('').astype(str))
    words = re.findall(r'\b\w+\b', all_titles.lower())
    
    # Remove common stopwords
    stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
                 'has', 'have', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
                 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which',
                 'who', 'when', 'where', 'why', 'how'}
    
    filtered_words = [w for w in words if len(w) > 3 and w not in stopwords]
    top_words = Counter(filtered_words).most_common(10)
    
    # Trends by date
    if 'date' in df.columns:
        trends = df.groupby('date').size().reset_index(name='count')
    else:
        trends = pd.DataFrame()
    
    # Create statistics table
    stats_data = {
        'source': ['Hespress'],
        'nb_articles': [nb_articles],
        'top_word_1': [top_words[0][0] if len(top_words) > 0 else ''],
        'top_word_2': [top_words[1][0] if len(top_words) > 1 else ''],
        'top_word_3': [top_words[2][0] if len(top_words) > 2 else ''],
        'unique_authors': [df['author'].nunique() if 'author' in df.columns else 0],
        'unique_categories': [df['category'].nunique() if 'category' in df.columns else 0]
    }
    
    stats_df = pd.DataFrame(stats_data)
    
    # Save statistics
    output_file = "../data/gold/hespress_stats.csv"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    stats_df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"  ✓ Stats saved to {output_file}")
    
    # Save trends
    if not trends.empty:
        trends_file = "../data/gold/hespress_trends.csv"
        trends.to_csv(trends_file, index=False, encoding='utf-8')
        print(f"  ✓ Trends saved to {trends_file}")
    
    return stats_df

def analyze_cnn():
    """
    Gold Layer: Generate analytics for CNN data
    """
    print("\n[GOLD] Analyzing CNN data...")
    
    silver_file = "../data/silver/clean_cnn.csv"
    
    if not os.path.exists(silver_file):
        print(f"[ERROR] File not found: {silver_file}")
        return None
    
    df = pd.read_csv(silver_file, encoding='utf-8')
    
    # Article count
    nb_articles = len(df)
    print(f"  Total articles: {nb_articles}")
    
    # Top words from titles
    all_titles = ' '.join(df['title'].fillna('').astype(str))
    words = re.findall(r'\b\w+\b', all_titles.lower())
    
    # Remove common stopwords
    stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
                 'has', 'have', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
                 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
                 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which',
                 'who', 'when', 'where', 'why', 'how'}
    
    filtered_words = [w for w in words if len(w) > 3 and w not in stopwords]
    top_words = Counter(filtered_words).most_common(10)
    
    # Trends by date
    if 'date' in df.columns:
        trends = df.groupby('date').size().reset_index(name='count')
    else:
        trends = pd.DataFrame()
    
    # Create statistics table
    stats_data = {
        'source': ['CNN'],
        'nb_articles': [nb_articles],
        'top_word_1': [top_words[0][0] if len(top_words) > 0 else ''],
        'top_word_2': [top_words[1][0] if len(top_words) > 1 else ''],
        'top_word_3': [top_words[2][0] if len(top_words) > 2 else ''],
        'unique_authors': [df['author'].nunique() if 'author' in df.columns else 0],
        'unique_categories': [df['category'].nunique() if 'category' in df.columns else 0]
    }
    
    stats_df = pd.DataFrame(stats_data)
    
    # Save statistics
    output_file = "../data/gold/cnn_stats.csv"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    stats_df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"  ✓ Stats saved to {output_file}")
    
    # Save trends
    if not trends.empty:
        trends_file = "../data/gold/cnn_trends.csv"
        trends.to_csv(trends_file, index=False, encoding='utf-8')
        print(f"  ✓ Trends saved to {trends_file}")
    
    return stats_df

def generate_combined_stats():
    """
    Gold Layer: Generate combined statistics from all sources
    """
    print("\n[GOLD] Generating combined statistics...")
    
    silver_file = "../data/silver/clean_all_sources.csv"
    
    if not os.path.exists(silver_file):
        print(f"[ERROR] File not found: {silver_file}")
        return
    
    df = pd.read_csv(silver_file, encoding='utf-8')
    
    # Statistics by source
    stats = df.groupby("source").size().reset_index(name="nb_articles")
    
    output_file = "../data/gold/stats.csv"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    stats.to_csv(output_file, index=False, encoding='utf-8')
    print(f"  ✓ Combined stats saved to {output_file}")
    
    # Statistics by category
    if 'category' in df.columns:
        category_stats = df.groupby("category").size().reset_index(name="nb_articles")
        category_stats = category_stats.sort_values('nb_articles', ascending=False)
        
        category_file = "../data/gold/stats_by_category.csv"
        category_stats.to_csv(category_file, index=False, encoding='utf-8')
        print(f"  ✓ Category stats saved to {category_file}")
    
    # Print summary
    print(f"\n  Total articles: {len(df)}")
    print(f"  Sources: {stats['source'].tolist()}")
    print(f"  Articles per source:\n{stats}")

if __name__ == "__main__":
    print("=" * 60)
    print("GOLD LAYER - Analytics & Indicators")
    print("=" * 60)
    
    # Analyze individual sources
    analyze_hespress()
    analyze_cnn()
    
    # Generate combined statistics
    generate_combined_stats()
    
    print("\n" + "=" * 60)
    print("Gold layer analytics complete!")
    print("=" * 60)
