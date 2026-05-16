"""
Data Quality Validation Module
Ensures data meets quality standards before loading to warehouse
"""

import pandas as pd
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataQualityValidator:
    """
    Validates data quality with configurable rules
    """
    
    def __init__(self):
        self.validation_rules = {
            'title': {
                'required': True,
                'min_length': 5,
                'max_length': 500,
                'description': 'Article title'
            },
            'date': {
                'required': True,
                'format': 'datetime',
                'description': 'Publication date'
            },
            'content': {
                'required': False,
                'min_length': 20,
                'description': 'Article content'
            },
            'url': {
                'required': True,
                'pattern': 'url',
                'description': 'Article URL'
            },
            'source': {
                'required': True,
                'min_length': 1,
                'description': 'News source'
            }
        }
        
        self.quality_report = {
            'total_records': 0,
            'valid_records': 0,
            'invalid_records': 0,
            'issues': []
        }
    
    def validate_dataframe(self, df):
        """
        Validate entire dataframe
        Returns cleaned dataframe and quality report
        """
        logger.info(f"Starting data quality validation on {len(df)} records...")
        
        self.quality_report['total_records'] = len(df)
        valid_df = df.copy()
        
        # 1. Remove rows with missing titles
        initial_count = len(valid_df)
        valid_df = valid_df[valid_df['title'].notna()]
        valid_df = valid_df[valid_df['title'].astype(str).str.strip() != '']
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} rows with missing titles")
            self.quality_report['issues'].append(f"Missing titles: {removed}")
        
        # 2. Validate title length
        initial_count = len(valid_df)
        valid_df = valid_df[
            (valid_df['title'].astype(str).str.len() >= self.validation_rules['title']['min_length']) &
            (valid_df['title'].astype(str).str.len() <= self.validation_rules['title']['max_length'])
        ]
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} rows with invalid title length")
            self.quality_report['issues'].append(f"Invalid title length: {removed}")
        
        # 3. Remove rows with missing dates
        initial_count = len(valid_df)
        valid_df = valid_df[valid_df['date'].notna()]
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} rows with missing dates")
            self.quality_report['issues'].append(f"Missing dates: {removed}")
        
        # 4. Validate content length if present
        if 'content' in valid_df.columns:
            initial_count = len(valid_df)
            valid_df = valid_df[
                (valid_df['content'].isna()) |
                (valid_df['content'].astype(str).str.len() >= self.validation_rules['content']['min_length'])
            ]
            removed = initial_count - len(valid_df)
            if removed > 0:
                logger.warning(f"[QUALITY] Removed {removed} rows with content too short")
                self.quality_report['issues'].append(f"Content too short: {removed}")
        
        # 5. Validate URL presence
        initial_count = len(valid_df)
        valid_df = valid_df[valid_df['url'].notna()]
        valid_df = valid_df[valid_df['url'].astype(str).str.strip() != '']
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} rows with missing URLs")
            self.quality_report['issues'].append(f"Missing URLs: {removed}")
        
        # 6. Validate source
        initial_count = len(valid_df)
        valid_df = valid_df[valid_df['source'].notna()]
        valid_df = valid_df[valid_df['source'].astype(str).str.strip() != '']
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} rows with missing source")
            self.quality_report['issues'].append(f"Missing source: {removed}")
        
        # 7. Remove complete duplicates
        initial_count = len(valid_df)
        valid_df = valid_df.drop_duplicates(subset=['title', 'url'], keep='first')
        removed = initial_count - len(valid_df)
        if removed > 0:
            logger.warning(f"[QUALITY] Removed {removed} duplicate records")
            self.quality_report['issues'].append(f"Duplicates: {removed}")
        
        # Update report
        self.quality_report['valid_records'] = len(valid_df)
        self.quality_report['invalid_records'] = self.quality_report['total_records'] - len(valid_df)
        
        # Log summary
        self.print_quality_report()
        
        return valid_df
    
    def validate_field(self, value, field_name):
        """
        Validate single field value
        """
        if field_name not in self.validation_rules:
            return True
        
        rule = self.validation_rules[field_name]
        
        # Check if required
        if rule.get('required', False):
            if pd.isna(value) or value == '':
                return False
        
        # Check length
        if 'min_length' in rule:
            if len(str(value)) < rule['min_length']:
                return False
        
        if 'max_length' in rule:
            if len(str(value)) > rule['max_length']:
                return False
        
        return True
    
    def print_quality_report(self):
        """
        Print quality validation report
        """
        print("\n" + "=" * 60)
        print("DATA QUALITY REPORT")
        print("=" * 60)
        print(f"\nTotal records scanned:    {self.quality_report['total_records']}")
        print(f"Valid records:            {self.quality_report['valid_records']}")
        print(f"Invalid records removed:  {self.quality_report['invalid_records']}")
        
        if self.quality_report['valid_records'] > 0:
            pct_valid = (self.quality_report['valid_records'] / self.quality_report['total_records'] * 100)
            print(f"Quality score:            {pct_valid:.1f}%")
        
        if self.quality_report['issues']:
            print("\nIssues found:")
            for issue in self.quality_report['issues']:
                print(f"  • {issue}")
        else:
            print("\n✓ No quality issues found")
        
        print("=" * 60 + "\n")
    
    def get_report(self):
        """
        Return quality report as dictionary
        """
        return self.quality_report


def apply_quality_standards(df):
    """
    Apply data quality standards to dataframe
    
    Rules:
    - Title is required and 5-500 characters
    - Date is required
    - Content minimum 20 characters (if present)
    - URL is required
    - Source is required
    - Remove duplicates
    """
    validator = DataQualityValidator()
    return validator.validate_dataframe(df)


# Example usage
if __name__ == "__main__":
    # Test data
    test_data = {
        'title': [
            'Valid Article Title',
            '',  # Missing title
            'Short',
            'Valid Another Article',
            'Valid Article Title',  # Duplicate
        ],
        'date': [
            '2026-05-11',
            '2026-05-11',
            '2026-05-11',
            None,  # Missing date
            '2026-05-11',
        ],
        'content': [
            'This is valid content with enough length',
            'Valid content',
            'Short',
            'Valid content here',
            'This is valid content with enough length',
        ],
        'url': [
            'https://example.com/1',
            'https://example.com/2',
            'https://example.com/3',
            'https://example.com/4',
            'https://example.com/1',  # Duplicate URL
        ],
        'source': ['CNN', 'Hespress', 'CNN', 'Hespress', 'CNN']
    }
    
    df = pd.DataFrame(test_data)
    
    print("BEFORE:")
    print(df)
    
    clean_df = apply_quality_standards(df)
    
    print("\nAFTER:")
    print(clean_df)
