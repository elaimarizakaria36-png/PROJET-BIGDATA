#!/usr/bin/env python3
"""
Rekrute Job Scraper
Scrapes IT & AI job offers from Rekrute.com
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import logging
from datetime import datetime
from pathlib import Path
import re

logger = logging.getLogger(__name__)

class RekruteScraper:
    """Scraper for Rekrute job offers"""

    def __init__(self):
        self.base_url = "https://www.rekrute.com"
        self.search_terms = [
            "data engineer",
            "data scientist",
            "machine learning engineer",
            "ai engineer",
            "python developer",
            "data analyst",
            "big data engineer",
            "ml engineer",
            "ai/ml engineer",
            "deep learning engineer"
        ]
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }

    def get_job_details(self, job_url):
        """Extract detailed job information from job page"""
        try:
            response = requests.get(job_url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract job details
            title = ""
            company = ""
            location = ""
            salary = ""
            contract_type = "CDI"
            description = ""
            date_posted = datetime.now().strftime('%Y-%m-%d')

            # Title
            title_elem = soup.find('h1', {'class': 'title'})
            if title_elem:
                title = title_elem.get_text(strip=True)

            # Company
            company_elem = soup.find('h2', {'class': 'company'})
            if company_elem:
                company = company_elem.get_text(strip=True)

            # Location and other details
            details_elem = soup.find('div', {'class': 'details'})
            if details_elem:
                spans = details_elem.find_all('span')
                for span in spans:
                    text = span.get_text(strip=True)
                    if 'Casablanca' in text or 'Rabat' in text or 'Marrakech' in text:
                        location = text
                    elif '€' in text or 'DH' in text or 'MAD' in text:
                        salary = text
                    elif 'CDI' in text or 'CDD' in text or 'Stage' in text:
                        contract_type = text

            # Description
            desc_elem = soup.find('div', {'class': 'content'})
            if desc_elem:
                description = desc_elem.get_text(strip=True)

            return {
                'title': title,
                'company': company,
                'location': location,
                'salary': salary,
                'contract_type': contract_type,
                'skills': self.extract_skills(description),
                'publication_date': date_posted,
                'description': description[:1000] if description else '',  # Truncate
                'source': 'Rekrute',
                'url': job_url
            }

        except Exception as e:
            logger.error(f"Error extracting job details from {job_url}: {str(e)}")
            return None

    def extract_skills(self, description):
        """Extract IT/AI skills from job description"""
        if not description:
            return ""

        skills_keywords = [
            'python', 'sql', 'java', 'javascript', 'c++', 'c#', 'r', 'scala',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            'spark', 'hadoop', 'kafka', 'airflow', 'docker', 'kubernetes',
            'aws', 'azure', 'gcp', 'linux', 'git', 'jenkins', 'power bi',
            'tableau', 'excel', 'machine learning', 'deep learning', 'ai',
            'data science', 'big data', 'data engineering', 'etl', 'data warehouse'
        ]

        found_skills = []
        desc_lower = description.lower()

        for skill in skills_keywords:
            if skill in desc_lower:
                found_skills.append(skill.title())

        return ', '.join(found_skills)

    def scrape_search_page(self, search_term, page=1):
        """Scrape a single search results page"""
        jobs = []

        try:
            # Build search URL
            url = f"{self.base_url}/offres.html?q={search_term.replace(' ', '+')}&p={page}"

            logger.info(f"Scraping Rekrute: {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Find job cards
            job_cards = soup.find_all('div', {'class': 'post-content'})

            for card in job_cards:
                try:
                    # Extract job link
                    title_link = card.find('a', {'class': 'titreJob'})
                    if title_link and 'href' in title_link.attrs:
                        job_url = self.base_url + title_link['href']

                        # Get detailed job info
                        job_details = self.get_job_details(job_url)
                        if job_details:
                            jobs.append(job_details)

                    # Add delay to be respectful
                    time.sleep(random.uniform(1, 3))

                except Exception as e:
                    logger.error(f"Error processing job card: {str(e)}")
                    continue

        except Exception as e:
            logger.error(f"Error scraping search page: {str(e)}")

        return jobs

    def scrape_all_pages(self, search_term, max_pages=3):
        """Scrape multiple pages for a search term"""
        all_jobs = []

        for page in range(1, max_pages + 1):
            logger.info(f"Scraping page {page} for '{search_term}'")
            jobs = self.scrape_search_page(search_term, page)
            all_jobs.extend(jobs)

            if len(jobs) < 10:  # Likely last page
                break

            # Add delay between pages
            time.sleep(random.uniform(2, 5))

        return all_jobs

def scrape_rekrute():
    """Main scraping function for Rekrute"""
    scraper = RekruteScraper()
    all_jobs = []

    logger.info("Starting Rekrute scraping...")

    for search_term in scraper.search_terms:
        logger.info(f"Searching for: {search_term}")
        jobs = scraper.scrape_all_pages(search_term)
        all_jobs.extend(jobs)
        logger.info(f"Found {len(jobs)} jobs for '{search_term}'")

        # Add delay between search terms
        time.sleep(random.uniform(3, 7))

    # Create DataFrame and save
    if all_jobs:
        df = pd.DataFrame(all_jobs)

        # Save to bronze layer
        bronze_path = Path(__file__).parent.parent / "data" / "bronze"
        bronze_path.mkdir(parents=True, exist_ok=True)

        csv_path = bronze_path / "rekrute_jobs.csv"
        json_path = bronze_path / "rekrute_jobs.json"

        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        df.to_json(json_path, orient='records', indent=2, date_format='iso', force_ascii=False)

        logger.info(f"Saved {len(df)} Rekrute jobs to bronze layer")
        print(f"✓ Saved {len(df)} jobs from Rekrute")

        return len(df)
    else:
        logger.warning("No jobs found from Rekrute")
        return 0

if __name__ == "__main__":
    scrape_rekrute()