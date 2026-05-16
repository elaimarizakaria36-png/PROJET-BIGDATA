#!/usr/bin/env python3
"""
Streamlit Frontend Configuration and Setup
"""

import streamlit as st
import os
from datetime import datetime

# Page configuration settings
STREAMLIT_CONFIG = {
    "theme": {
        "primaryColor": "#3498db",
        "backgroundColor": "#ecf0f1",
        "secondaryBackgroundColor": "#bdc3c7",
        "textColor": "#2c3e50",
        "font": "sans serif"
    }
}

# Database credentials
DB_CONFIG = {
    'server': os.getenv('SQL_SERVER', 'DESKTOP-GSG7AD1\\SQLEXPRESS'),
    'database': os.getenv('SQL_DATABASE', 'JobMarketDW'),
    'username': os.getenv('SQL_USERNAME', None),  # None for Windows Auth
    'password': os.getenv('SQL_PASSWORD', None),  # None for Windows Auth
    'driver': '{ODBC Driver 17 for SQL Server}',
    'trusted_connection': True  # Use Windows Authentication
}

# Dashboard colors
COLORS = {
    'primary': '#3498db',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'info': '#3498db',
    'light': '#ecf0f1',
    'dark': '#2c3e50'
}

# Skill categories for filtering
SKILL_CATEGORIES = {
    "Programming Languages": ["python", "java", "scala", "javascript", "typescript", "c++", "c#", "golang", "rust", "r"],
    "Databases": ["sql", "mongodb", "postgresql", "mysql", "oracle", "cassandra", "redis", "elasticsearch"],
    "Cloud Platforms": ["aws", "azure", "gcp", "kubernetes", "docker", "openstack"],
    "Data Tools": ["spark", "hadoop", "kafka", "airflow", "luigi", "databricks", "snowflake", "bigquery"],
    "AI/ML": ["tensorflow", "pytorch", "scikit-learn", "keras", "nlp", "machine learning", "deep learning", "ai"],
    "DevOps": ["docker", "kubernetes", "jenkins", "gitlab", "github", "terraform", "ansible"],
    "Analytics": ["tableau", "power bi", "looker", "grafana", "splunk", "datadog"]
}

# AI-related keywords
AI_KEYWORDS = [
    'ai', 'artificial intelligence', 'machine learning', 'deep learning', 'nlp',
    'tensorflow', 'pytorch', 'scikit-learn', 'keras', 'data scientist',
    'ml engineer', 'ai engineer', 'neural network', 'llm', 'generative ai'
]

# Page titles and descriptions
PAGE_INFO = {
    "home": {
        "title": "Dashboard",
        "emoji": "🏠",
        "description": "Main analytics dashboard with KPIs and trends"
    },
    "search": {
        "title": "Job Search",
        "emoji": "🔍",
        "description": "Search and filter job listings"
    },
    "skills": {
        "title": "Skills Analysis",
        "emoji": "🎯",
        "description": "Analyze in-demand skills and combinations"
    },
    "trends": {
        "title": "Market Trends",
        "emoji": "📈",
        "description": "Track market trends and AI job growth"
    },
    "about": {
        "title": "About",
        "emoji": "ℹ️",
        "description": "Project documentation and information"
    }
}

def get_app_info():
    """Get application information"""
    return {
        "name": "Job Market Analytics Platform",
        "version": "1.0.0",
        "description": "Real-time IT & AI job market analytics",
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

def format_large_number(num):
    """Format large numbers for display"""
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K"
    else:
        return str(num)

def extract_skills_from_string(skills_str):
    """Extract and clean skills from string"""
    if not skills_str or skills_str == '[]':
        return []
    try:
        skills_text = str(skills_str).replace('[', '').replace(']', '').replace('"', '').replace("'", '')
        return [s.strip() for s in skills_text.split(',') if s.strip()]
    except:
        return []

def categorize_skill(skill):
    """Categorize a skill"""
    skill_lower = skill.lower()
    for category, keywords in SKILL_CATEGORIES.items():
        if any(keyword in skill_lower for keyword in keywords):
            return category
    return "Other"

def is_ai_related(text):
    """Check if text is related to AI"""
    if not text:
        return False
    text_lower = str(text).lower()
    return any(keyword in text_lower for keyword in AI_KEYWORDS)

def get_contract_type_emoji(contract_type):
    """Get emoji for contract type"""
    emojis = {
        'CDI': '💼',
        'CDD': '📅',
        'Stage': '🎓',
        'Freelance': '🚀',
        'Alternance': '📚'
    }
    return emojis.get(contract_type, '📋')

def format_date(date):
    """Format date for display"""
    if date:
        return date.strftime("%Y-%m-%d")
    return "N/A"
