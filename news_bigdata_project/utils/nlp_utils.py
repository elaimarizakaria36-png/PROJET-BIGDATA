import re
from collections import Counter
from bs4 import BeautifulSoup
from langdetect import detect, DetectorFactory

DetectorFactory.seed = 0

DEFAULT_STOPWORDS = {
    'the', 'and', 'for', 'with', 'that', 'this', 'from', 'have', 'will',
    'their', 'about', 'which', 'would', 'there', 'these', 'could', 'should',
    'after', 'such', 'when', 'where', 'what', 'your', 'your', 'more', 'than',
    'into', 'over', 'also', 'news', 'report', 'today', 'latest'
}


def clean_html(raw_html):
    if not raw_html:
        return ''
    soup = BeautifulSoup(str(raw_html), 'html.parser')
    return soup.get_text(separator=' ', strip=True)


def detect_language(text):
    text = str(text or '').strip()
    if not text:
        return 'unknown'
    try:
        return detect(text)
    except Exception:
        return 'unknown'


def extract_top_keywords(text, top_n=10):
    text = clean_html(text).lower()
    text = re.sub(r"[^a-z0-9\s]", ' ', text)
    tokens = re.findall(r"\b[a-z0-9]{3,}\b", text)
    if not tokens:
        return []

    stopwords = DEFAULT_STOPWORDS.copy()
    try:
        import nltk
        from nltk.corpus import stopwords as nltk_stopwords
        stopwords.update(nltk_stopwords.words('english'))
    except Exception:
        pass

    filtered = [token for token in tokens if token not in stopwords]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(top_n)]
