#!/usr/bin/env python3
"""
NLP Utilities for Job Market Analysis
Text processing, language detection, and keyword extraction
"""

import re
import logging
from collections import Counter
from langdetect import detect, DetectorFactory
from bs4 import BeautifulSoup
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

logger = logging.getLogger(__name__)

# Ensure NLTK data is downloaded
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

# Set seed for consistent language detection
DetectorFactory.seed = 0

def clean_html(text):
    """
    Clean HTML tags and unwanted characters from text

    Args:
        text (str): Raw text with HTML

    Returns:
        str: Cleaned text
    """
    if not text or not isinstance(text, str):
        return ""

    try:
        # Remove HTML tags
        soup = BeautifulSoup(text, 'html.parser')
        clean_text = soup.get_text()

        # Remove extra whitespace
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()

        # Remove special characters but keep basic punctuation
        clean_text = re.sub(r'[^\w\s.,!?-]', '', clean_text)

        return clean_text

    except Exception as e:
        logger.error(f"Error cleaning HTML: {str(e)}")
        return text

def detect_language(text):
    """
    Detect the language of the text

    Args:
        text (str): Text to analyze

    Returns:
        str: Language code (e.g., 'en', 'fr', 'ar')
    """
    if not text or not isinstance(text, str) or len(text.strip()) < 10:
        return "unknown"

    try:
        # Clean text first
        clean_text = clean_html(text)

        # Detect language
        lang = detect(clean_text)

        return lang

    except Exception as e:
        logger.warning(f"Language detection failed: {str(e)}")
        return "unknown"

def extract_top_keywords(text, max_keywords=10):
    """
    Extract top keywords from text using NLP techniques

    Args:
        text (str): Text to analyze
        max_keywords (int): Maximum number of keywords to return

    Returns:
        str: Comma-separated list of top keywords
    """
    if not text or not isinstance(text, str):
        return ""

    try:
        # Clean text
        clean_text = clean_html(text)

        if len(clean_text) < 50:  # Too short for meaningful analysis
            return ""

        # Tokenize
        tokens = word_tokenize(clean_text.lower())

        # Remove stopwords
        stop_words = set(stopwords.words(['english', 'french', 'arabic']))
        filtered_tokens = [word for word in tokens if word.isalnum() and word not in stop_words and len(word) > 2]

        # Lemmatize
        lemmatizer = WordNetLemmatizer()
        lemmatized_tokens = [lemmatizer.lemmatize(token) for token in filtered_tokens]

        # Count frequencies
        word_freq = Counter(lemmatized_tokens)

        # Get top keywords
        top_keywords = [word for word, freq in word_freq.most_common(max_keywords)]

        return ', '.join(top_keywords)

    except Exception as e:
        logger.error(f"Error extracting keywords: {str(e)}")
        return ""

def extract_technical_skills(text):
    """
    Extract technical skills from job description

    Args:
        text (str): Job description text

    Returns:
        list: List of detected technical skills
    """
    if not text or not isinstance(text, str):
        return []

    # Technical skills database
    skills_database = {
        'programming_languages': [
            'python', 'java', 'javascript', 'c++', 'c#', 'r', 'scala', 'php',
            'ruby', 'go', 'rust', 'typescript', 'kotlin', 'swift', 'perl'
        ],
        'data_science': [
            'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras',
            'jupyter', 'matplotlib', 'seaborn', 'plotly', 'bokeh'
        ],
        'big_data': [
            'spark', 'hadoop', 'kafka', 'airflow', 'flink', 'storm', 'hive',
            'pig', 'sqoop', 'oozie', 'zookeeper'
        ],
        'databases': [
            'sql', 'mysql', 'postgresql', 'mongodb', 'cassandra', 'redis',
            'elasticsearch', 'oracle', 'sqlite', 'dynamodb'
        ],
        'cloud': [
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform',
            'ansible', 'jenkins', 'gitlab', 'github actions'
        ],
        'bi_tools': [
            'power bi', 'tableau', 'qlik', 'looker', 'excel', 'ssis', 'ssrs'
        ],
        'devops': [
            'jenkins', 'git', 'github', 'gitlab', 'linux', 'bash', 'docker',
            'kubernetes', 'ansible', 'terraform'
        ],
        'ai_ml': [
            'machine learning', 'deep learning', 'ai', 'nlp', 'computer vision',
            'neural networks', 'reinforcement learning', 'supervised learning',
            'unsupervised learning'
        ]
    }

    found_skills = []
    text_lower = text.lower()

    for category, skills in skills_database.items():
        for skill in skills:
            if skill in text_lower:
                found_skills.append(f"{category}:{skill}")

    return found_skills

def calculate_text_similarity(text1, text2):
    """
    Calculate similarity between two texts using simple methods

    Args:
        text1 (str): First text
        text2 (str): Second text

    Returns:
        float: Similarity score (0-1)
    """
    if not text1 or not text2:
        return 0.0

    try:
        # Simple word overlap similarity
        words1 = set(clean_html(text1).lower().split())
        words2 = set(clean_html(text2).lower().split())

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        if not union:
            return 0.0

        return len(intersection) / len(union)

    except Exception as e:
        logger.error(f"Error calculating text similarity: {str(e)}")
        return 0.0

def summarize_job_description(text, max_length=200):
    """
    Create a summary of job description

    Args:
        text (str): Full job description
        max_length (int): Maximum summary length

    Returns:
        str: Summarized description
    """
    if not text or not isinstance(text, str):
        return ""

    try:
        clean_text = clean_html(text)

        if len(clean_text) <= max_length:
            return clean_text

        # Simple extractive summarization - take first sentences
        sentences = clean_text.split('.')
        summary = ""

        for sentence in sentences:
            if len(summary + sentence) <= max_length:
                summary += sentence + "."
            else:
                break

        return summary.strip()

    except Exception as e:
        logger.error(f"Error summarizing text: {str(e)}")
        return text[:max_length] if text else ""

if __name__ == "__main__":
    # Test functions
    test_text = """
    We are looking for a Python developer with experience in machine learning,
    data science, and big data technologies. The candidate should know SQL,
    pandas, numpy, and be familiar with AWS and Docker.
    """

    print("Original text:")
    print(test_text)
    print("\nCleaned text:")
    print(clean_html(test_text))
    print("\nDetected language:")
    print(detect_language(test_text))
    print("\nTop keywords:")
    print(extract_top_keywords(test_text))
    print("\nTechnical skills:")
    print(extract_technical_skills(test_text))