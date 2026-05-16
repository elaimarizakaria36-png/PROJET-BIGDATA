#!/usr/bin/env python3
"""
Data Quality Validation for Job Market Data
Validate data completeness, accuracy, and consistency
"""

import pandas as pd
import numpy as np
import logging
import re
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DataQualityValidator:
    """Data quality validation for job market data"""

    def __init__(self):
        self.validation_rules = {
            'title': {
                'required': True,
                'min_length': 5,
                'max_length': 200,
                'pattern': r'^[a-zA-Z0-9\s\-\(\)\[\]\+\&\,\.\'\"]+$'
            },
            'company': {
                'required': True,
                'min_length': 2,
                'max_length': 100
            },
            'location': {
                'required': False,  # Location can be empty for remote jobs
                'max_length': 100
            },
            'salary': {
                'required': False,  # Salary is often not disclosed
                'pattern': r'^[\d\s\-\+\€\$MAD\,]*$'
            },
            'contract_type': {
                'required': True,
                'allowed_values': ['CDI', 'CDD', 'Stage', 'Freelance', 'Remote']
            },
            'description': {
                'required': True,
                'min_length': 50,
                'max_length': 10000
            },
            'source': {
                'required': True,
                'allowed_values': ['Indeed', 'LinkedIn', 'Rekrute', 'Emploi.ma']
            },
            'url': {
                'required': True,
                'pattern': r'^https?://'
            }
        }

    def _validate_business_rules(self, row):
        """Validate business rules specific to job data"""
        issues = []

        # Validate publication date is not in the future
        if 'publication_date' in row.index and not pd.isna(row['publication_date']):
            try:
                pub_date = pd.to_datetime(row['publication_date'])
                if pub_date > datetime.now() + timedelta(days=1):  # Allow 1 day grace
                    issues.append("Publication date is in the future")
            except:
                issues.append("Invalid publication date format")

        # Validate salary format if present
        if 'salary' in row.index and not pd.isna(row['salary']):
            salary_str = str(row['salary']).strip()
            # Should contain at least one digit if salary is mentioned
            if salary_str and not re.search(r'\d', salary_str):
                issues.append("Salary format invalid - no numeric values found")

        # Validate URL format
        if 'url' in row.index and not pd.isna(row['url']):
            url_str = str(row['url']).strip()
            if url_str and not url_str.startswith(('http://', 'https://')):
                issues.append("URL must start with http:// or https://")

        # Validate title contains job-related keywords
        if 'title' in row.index and not pd.isna(row['title']):
            title_str = str(row['title']).lower().strip()
            job_keywords = ['developer', 'engineer', 'analyst', 'scientist', 'manager',
                           'architect', 'consultant', 'specialist', 'lead', 'senior']
            if not any(keyword in title_str for keyword in job_keywords):
                issues.append("Title does not appear to be a job title")

        return issues


def validate_job_data(df):
    """
    Validate job market data according to quality rules

    Args:
        df (pd.DataFrame): DataFrame to validate

    Returns:
        tuple: (valid_df, quality_report)
    """
    logger.info(f"Starting data quality validation on {len(df)} records...")

    validator = DataQualityValidator()
    quality_report = {
        'total_records': len(df),
        'valid_records': 0,
        'invalid_records': 0,
        'issues_found': {},
        'quality_score': 0.0
    }

    valid_records = []

    for idx, row in df.iterrows():
        is_valid = True
        record_issues = []

        # Validate each field
        for field, rules in validator.validation_rules.items():
            if field not in row.index:
                continue

            value = row[field]

            # Check required fields
            if rules.get('required', False) and (pd.isna(value) or str(value).strip() == ''):
                record_issues.append(f"Missing required field: {field}")
                is_valid = False
                quality_report['issues_found'].setdefault(f"missing_{field}", 0)
                quality_report['issues_found'][f"missing_{field}"] += 1
                continue

            # Skip further validation if field is empty and not required
            if pd.isna(value) or str(value).strip() == '':
                continue

            value_str = str(value).strip()

            # Check minimum length
            if 'min_length' in rules and len(value_str) < rules['min_length']:
                record_issues.append(f"{field} too short: {len(value_str)} < {rules['min_length']}")
                is_valid = False
                quality_report['issues_found'].setdefault(f"{field}_too_short", 0)
                quality_report['issues_found'][f"{field}_too_short"] += 1

            # Check maximum length
            if 'max_length' in rules and len(value_str) > rules['max_length']:
                record_issues.append(f"{field} too long: {len(value_str)} > {rules['max_length']}")
                is_valid = False
                quality_report['issues_found'].setdefault(f"{field}_too_long", 0)
                quality_report['issues_found'][f"{field}_too_long"] += 1

            # Check pattern
            if 'pattern' in rules and not re.match(rules['pattern'], value_str):
                record_issues.append(f"{field} format invalid")
                is_valid = False
                quality_report['issues_found'].setdefault(f"{field}_invalid_format", 0)
                quality_report['issues_found'][f"{field}_invalid_format"] += 1

            # Check allowed values
            if 'allowed_values' in rules and value_str not in rules['allowed_values']:
                # Allow case-insensitive matching
                if not any(val.lower() == value_str.lower() for val in rules['allowed_values']):
                    record_issues.append(f"{field} value not allowed: {value_str}")
                    is_valid = False
                    quality_report['issues_found'].setdefault(f"{field}_invalid_value", 0)
                    quality_report['issues_found'][f"{field}_invalid_value"] += 1

        # Additional business logic validations
        record_issues.extend(validator._validate_business_rules(row))

        if is_valid and not record_issues:
            valid_records.append(row)
            quality_report['valid_records'] += 1
        else:
            quality_report['invalid_records'] += 1
            if record_issues:
                logger.warning(f"Record {idx} invalid: {', '.join(record_issues)}")

    # Calculate quality score
    if quality_report['total_records'] > 0:
        quality_report['quality_score'] = (quality_report['valid_records'] / quality_report['total_records']) * 100

    valid_df = pd.DataFrame(valid_records)

    logger.info(f"Quality validation complete: {quality_report['valid_records']}/{quality_report['total_records']} records valid")
    logger.info(f"Quality score: {quality_report['quality_score']:.1f}%")

    return valid_df, quality_report

    # Validate publication date is not in the future
    if 'publication_date' in row.index and not pd.isna(row['publication_date']):
        try:
            pub_date = pd.to_datetime(row['publication_date'])
            if pub_date > datetime.now() + timedelta(days=1):  # Allow 1 day grace
                issues.append("Publication date is in the future")
        except:
            issues.append("Invalid publication date format")

    # Validate salary format if present
    if 'salary' in row.index and not pd.isna(row['salary']):
        salary_str = str(row['salary']).strip()
        # Should contain at least one digit if salary is mentioned
        if salary_str and not re.search(r'\d', salary_str):
            issues.append("Salary format invalid - no numeric values found")

    # Validate URL format
    if 'url' in row.index and not pd.isna(row['url']):
        url_str = str(row['url']).strip()
        if url_str and not url_str.startswith(('http://', 'https://')):
            issues.append("URL must start with http:// or https://")

    # Validate title contains job-related keywords
    if 'title' in row.index and not pd.isna(row['title']):
        title_str = str(row['title']).lower().strip()
        job_keywords = ['developer', 'engineer', 'analyst', 'scientist', 'manager',
                       'architect', 'consultant', 'specialist', 'lead', 'senior']
        if not any(keyword in title_str for keyword in job_keywords):
            issues.append("Title does not appear to be a job title")

    return issues

def generate_quality_report(quality_report):
    """Generate a formatted quality report"""
    report = f"""
============================================================
DATA QUALITY REPORT
============================================================

Total records scanned:    {quality_report['total_records']}
Valid records:            {quality_report['valid_records']}
Invalid records removed:  {quality_report['invalid_records']}

Quality score:            {quality_report['quality_score']:.1f}%

Issues found:
"""

    if quality_report['issues_found']:
        for issue, count in quality_report['issues_found'].items():
            report += f"  • {issue.replace('_', ' ').title()}: {count}\n"
    else:
        report += "  ✓ No quality issues found\n"

    report += "============================================================\n"

    return report

def validate_data_completeness(df):
    """Calculate data completeness metrics"""
    completeness = {}

    for column in df.columns:
        non_null = df[column].notna().sum()
        total = len(df)
        completeness[column] = (non_null / total) * 100 if total > 0 else 0

    return completeness

def detect_data_anomalies(df):
    """Detect potential data anomalies"""
    anomalies = {}

    # Check for suspiciously short titles
    if 'title' in df.columns:
        short_titles = df[df['title'].str.len() < 10]['title'].tolist()
        if short_titles:
            anomalies['short_titles'] = short_titles[:5]  # Show first 5

    # Check for duplicate titles from same company
    if 'title' in df.columns and 'company' in df.columns:
        duplicates = df[df.duplicated(subset=['title', 'company'], keep=False)]
        if not duplicates.empty:
            anomalies['duplicate_jobs'] = len(duplicates)

    # Check for future dates
    if 'publication_date' in df.columns:
        try:
            future_dates = df[pd.to_datetime(df['publication_date']) > datetime.now()]
            if not future_dates.empty:
                anomalies['future_dates'] = len(future_dates)
        except:
            pass

    return anomalies

if __name__ == "__main__":
    # Test with sample data
    sample_data = {
        'title': ['Data Scientist', 'Python Developer', '', 'Invalid@Title!'],
        'company': ['Google', 'Microsoft', '', ''],
        'location': ['Casablanca', 'Rabat', 'Remote', ''],
        'salary': ['5000€', '6000-8000€', '', 'invalid'],
        'contract_type': ['CDI', 'CDD', 'Stage', 'Invalid'],
        'description': ['Long description here...' * 10, 'Short', '', 'Valid description'],
        'source': ['Indeed', 'LinkedIn', 'Rekrute', 'Invalid'],
        'url': ['https://example.com', 'http://test.com', '', 'invalid-url']
    }

    df = pd.DataFrame(sample_data)
    valid_df, report = validate_job_data(df)

    print(generate_quality_report(report))
    print(f"Valid records: {len(valid_df)}")