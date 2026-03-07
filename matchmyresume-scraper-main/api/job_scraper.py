"""
Unified Job Scraper Module
Scrapes jobs from multiple sources: Internshala, Remotive, and others.
"""

import requests
import logging
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import re
from typing import List, Dict, Optional
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Headers to mimic a real browser
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}


def scrape_internshala(interest: str = "machine learning", max_jobs: int = 10) -> List[Dict]:
    """
    Scrape internships from Internshala.
    
    Args:
        interest: Job category/interest (e.g., "machine learning", "web development")
        max_jobs: Maximum number of jobs to scrape
        
    Returns:
        List of job dictionaries
    """
    jobs = []
    try:
        # Format the URL
        interest_slug = '-'.join(interest.lower().split(' '))
        url = f"https://internshala.com/internships/{interest_slug}-internship/page-1/"
        
        logging.info(f"Scraping Internshala: {url}")
        response = requests.get(url, headers=HEADERS, timeout=15)
        
        if response.status_code != 200:
            logging.warning(f"Internshala returned status {response.status_code}")
            return jobs
        
        soup = BeautifulSoup(response.content, 'html.parser')
        internship_divs = soup.find_all('div', class_='individual_internship')
        
        logging.info(f"Found {len(internship_divs)} internships on Internshala")
        
        for i, internship in enumerate(internship_divs[:max_jobs]):
            try:
                # Extract title
                title_elem = internship.find('a', class_='job-title-href')
                if not title_elem:
                    continue
                    
                title = title_elem.text.strip()
                link = title_elem.get('href', '')
                if link and not link.startswith('http'):
                    link = f"https://internshala.com{link}"
                
                # Extract company
                company_elem = internship.find('p', class_='company-name')
                company = company_elem.text.strip() if company_elem else "N/A"
                
                # Extract location
                location_elem = internship.find('div', class_='locations')
                location = location_elem.text.strip() if location_elem else "N/A"
                
                # Get full job description
                description = ""
                skills_list = []
                
                if link:
                    try:
                        job_response = requests.get(link, headers=HEADERS, timeout=10)
                        if job_response.status_code == 200:
                            job_soup = BeautifulSoup(job_response.content, 'html.parser')
                            
                            # Extract description
                            desc_elem = job_soup.find('div', class_='text-container')
                            if desc_elem:
                                description = desc_elem.get_text(separator='\n', strip=True)
                            
                            # Extract skills
                            skill_elems = job_soup.find_all('span', class_='round_tabs')
                            skills_list = [skill.text.strip() for skill in skill_elems]
                            
                            time.sleep(1)  # Be polite to the server
                    except Exception as e:
                        logging.warning(f"Could not fetch details for {title}: {e}")
                
                job_data = {
                    "title": title,
                    "company": company,
                    "location": location,
                    "link": link,
                    "description": description,
                    "job_description": description,  # For compatibility
                    "skills": skills_list,
                    "source": "Internshala"
                }
                
                jobs.append(job_data)
                logging.info(f"Scraped {i+1}/{min(len(internship_divs), max_jobs)}: {title} at {company}")
                
            except Exception as e:
                logging.error(f"Error scraping internship {i+1}: {e}")
                continue
                
    except Exception as e:
        logging.error(f"Error scraping Internshala: {e}")
    
    return jobs


def scrape_remotive(category: str = "software-dev", max_jobs: int = 20) -> List[Dict]:
    """
    Scrape remote jobs from Remotive API.
    
    Args:
        category: Job category (e.g., "software-dev", "data", "design")
        max_jobs: Maximum number of jobs to scrape
        
    Returns:
        List of job dictionaries
    """
    jobs = []
    try:
        url = f"https://remotive.com/api/remote-jobs?category={category}&limit={max_jobs}"
        logging.info(f"Scraping Remotive: {url}")
        
        response = requests.get(url, headers=HEADERS, timeout=15)
        
        if response.status_code != 200:
            logging.warning(f"Remotive API returned status {response.status_code}")
            return jobs
        
        data = response.json()
        remote_jobs = data.get("jobs", [])
        
        logging.info(f"Found {len(remote_jobs)} jobs on Remotive")
        
        for job in remote_jobs[:max_jobs]:
            try:
                title = job.get("title", "N/A")
                company = job.get("company_name", "N/A")
                location = job.get("candidate_required_location", "Remote")
                link = job.get("url", "")
                description = job.get("description", "")
                
                # Clean HTML from description
                description = re.sub(r'<[^>]+>', '', description)
                description = re.sub(r'\s+', ' ', description).strip()
                
                # Extract skills from description (basic keyword matching)
                skills_list = []
                common_skills = ["Python", "JavaScript", "React", "Node.js", "Java", "AWS", "Docker", 
                               "Kubernetes", "SQL", "MongoDB", "PostgreSQL", "Git", "Linux"]
                description_lower = description.lower()
                for skill in common_skills:
                    if skill.lower() in description_lower:
                        skills_list.append(skill)
                
                job_data = {
                    "title": title,
                    "company": company,
                    "location": location,
                    "link": link,
                    "description": description,
                    "job_description": description,
                    "skills": skills_list,
                    "source": "Remotive"
                }
                
                jobs.append(job_data)
                
            except Exception as e:
                logging.error(f"Error processing Remotive job: {e}")
                continue
                
    except Exception as e:
        logging.error(f"Error scraping Remotive: {e}")
    
    return jobs


def scrape_all_sources(interests: List[str] = None, max_per_source: int = 10) -> pd.DataFrame:
    """
    Scrape jobs from all available sources.
    
    Args:
        interests: List of job interests/categories for Internshala
        max_per_source: Maximum jobs per source
        
    Returns:
        DataFrame with all scraped jobs
    """
    if interests is None:
        interests = ["machine learning", "web development", "software development"]
    
    all_jobs = []
    
    # Scrape Internshala for each interest
    for interest in interests:
        logging.info(f"Scraping Internshala for: {interest}")
        jobs = scrape_internshala(interest, max_jobs=max_per_source)
        all_jobs.extend(jobs)
        time.sleep(2)  # Be polite between requests
    
    # Scrape Remotive
    logging.info("Scraping Remotive")
    remotive_jobs = scrape_remotive(category="software-dev", max_jobs=max_per_source)
    all_jobs.extend(remotive_jobs)
    
    # Convert to DataFrame
    if all_jobs:
        df = pd.DataFrame(all_jobs)
        # Ensure all required columns exist
        required_cols = ["title", "company", "location", "link", "description", "job_description", "skills"]
        for col in required_cols:
            if col not in df.columns:
                df[col] = ""
        
        # Normalize column names
        df["Title"] = df["title"]
        df["Company"] = df["company"]
        df["Description"] = df["description"]
        df["Skills"] = df["skills"].apply(lambda x: ', '.join(x) if isinstance(x, list) else str(x))
        
        logging.info(f"Total jobs scraped: {len(df)}")
        return df
    else:
        logging.warning("No jobs scraped")
        return pd.DataFrame(columns=["title", "company", "location", "link", "description", "job_description", "skills", "Title", "Company", "Description", "Skills"])


def save_jobs_to_csv(df: pd.DataFrame, filepath: str = "internships.csv"):
    """
    Save scraped jobs to CSV file.
    
    Args:
        df: DataFrame with jobs
        filepath: Path to save CSV
    """
    try:
        # If file exists, append new jobs (avoid duplicates)
        if os.path.exists(filepath):
            existing_df = pd.read_csv(filepath)
            # Combine and remove duplicates based on title and company
            combined_df = pd.concat([existing_df, df], ignore_index=True)
            combined_df = combined_df.drop_duplicates(subset=['title', 'company'], keep='last')
            combined_df.to_csv(filepath, index=False)
            logging.info(f"Appended {len(df)} new jobs to {filepath} (total: {len(combined_df)})")
        else:
            df.to_csv(filepath, index=False)
            logging.info(f"Saved {len(df)} jobs to {filepath}")
    except Exception as e:
        logging.error(f"Error saving to CSV: {e}")


if __name__ == "__main__":
    # Test scraping
    print("Testing job scraper...")
    df = scrape_all_sources(interests=["machine learning"], max_per_source=5)
    print(f"\nScraped {len(df)} jobs")
    if len(df) > 0:
        print(df[["title", "company", "location"]].head())
        save_jobs_to_csv(df, "test_internships.csv")

