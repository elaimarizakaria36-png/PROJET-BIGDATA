#!/usr/bin/env python3
"""
Indeed Job Scraper
Scrapes IT & AI job offers from Indeed.com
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

class IndeedScraper:
    """Scraper for Indeed job offers"""

    def __init__(self):
        self.base_url = "https://ma.indeed.com"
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
            description = ""
            date_posted = datetime.now().strftime('%Y-%m-%d')

            # Title
            title_elem = soup.find('h1', {'class': 'jobsearch-JobInfoHeader-title'})
            if title_elem:
                title = title_elem.get_text(strip=True)

            # Company
            company_elem = soup.find('div', {'class': 'jobsearch-InlineCompanyRating'})
            if company_elem:
                company = company_elem.get_text(strip=True).split(' - ')[0]

            # Location
            location_elem = soup.find('div', {'class': 'jobsearch-JobInfoHeader-subtitle'})
            if location_elem:
                location_divs = location_elem.find_all('div')
                if len(location_divs) > 1:
                    location = location_divs[1].get_text(strip=True)

            # Salary
            salary_elem = soup.find('span', {'class': 'jobsearch-JobMetadataHeader-item'})
            if salary_elem and '€' in salary_elem.get_text():
                salary = salary_elem.get_text(strip=True)

            # Description
            desc_elem = soup.find('div', {'id': 'jobDescriptionText'})
            if desc_elem:
                description = desc_elem.get_text(strip=True)

            return {
                'title': title,
                'company': company,
                'location': location,
                'salary': salary,
                'contract_type': 'CDI',  # Default assumption
                'skills': self.extract_skills(description),
                'publication_date': date_posted,
                'description': description[:1000] if description else '',  # Truncate
                'source': 'Indeed',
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

    def scrape_search_page(self, search_term, page=0):
        """Scrape a single search results page"""
        jobs = []

        try:
            # Build search URL
            query = f"q={search_term.replace(' ', '+')}&l=Morocco"
            if page > 0:
                query += f"&start={page * 10}"

            url = f"{self.base_url}/jobs?{query}"

            logger.info(f"Scraping Indeed: {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Find job cards
            job_cards = soup.find_all('div', {'class': 'job_seen_beacon'})

            for card in job_cards:
                try:
                    # Extract basic info from card
                    title_elem = card.find('h2', {'class': 'jobTitle'})
                    if title_elem:
                        title_link = title_elem.find('a')
                        if title_link:
                            job_title = title_link.get_text(strip=True)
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

        for page in range(max_pages):
            logger.info(f"Scraping page {page + 1} for '{search_term}'")
            jobs = self.scrape_search_page(search_term, page)
            all_jobs.extend(jobs)

            if len(jobs) < 10:  # Likely last page
                break

            # Add delay between pages
            time.sleep(random.uniform(2, 5))

        return all_jobs

def scrape_indeed():
    """Main scraping function for Indeed"""
    scraper = IndeedScraper()
    all_jobs = []

    logger.info("Starting Indeed scraping...")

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

        csv_path = bronze_path / "indeed_jobs.csv"
        json_path = bronze_path / "indeed_jobs.json"

        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        df.to_json(json_path, orient='records', indent=2, date_format='iso', force_ascii=False)

        logger.info(f"Saved {len(df)} Indeed jobs to bronze layer")
        print(f"✓ Saved {len(df)} jobs from Indeed")

        return len(df)
    else:
        logger.warning("No jobs found from Indeed")
        return 0

if __name__ == "__main__":
    scrape_indeed()