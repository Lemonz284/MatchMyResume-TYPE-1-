from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
import time
import urllib.parse
import pandas as pd
import requests
from bs4 import BeautifulSoup

options = Options()
# options.add_argument("--headless")  # <-- this makes it headless
service = Service("/usr/bin/geckodriver")  # Your geckodriver path

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def scrape_internshala(interest, testing=False):
    BASE_URL = f"https://internshala.com/internships/{'-'.join(interest.split(' '))}-internship/page-1/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/58.0.3029.110 Safari/537.3"
    }
    response = requests.get(BASE_URL, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')

    internships = soup.find_all('div', class_='individual_internship')
    results = []

    for i, internship in enumerate(internships, start=1):
        try:
            title = internship.find('a', class_='job-title-href').text.strip()
            company = internship.find('p', class_='company-name').text.strip()
            location = internship.find('div', class_='locations').text.strip()
            stipend = internship.find('span', class_='stipend').text.strip()
            link = internship.find('a', class_='job-title-href')['href']
            full_link = "https://internshala.com" + link

            # Get job description
            job_response = requests.get(full_link, headers=headers)
            job_soup = BeautifulSoup(job_response.content, 'html.parser')
            job_description = job_soup.find('div', class_='text-container').text.strip("\n")
            
            skills = job_soup.find_all('span', class_='round_tabs')
            skills_list = [skill.text.strip() for skill in skills]

            internship_data = {
                "title": title,
                "company": company,
                "location": location,
                "stipend": stipend,
                "link": full_link,
                "job_description": job_description,
                "skills": skills_list
            }

            results.append(internship_data)

            if testing:
                logging.info(f"Scraped internship {i}: {title} at {company}")

        except Exception as e:
            logging.error(f"Error scraping internship {i}: {e}")
            continue

    return results

def generate_pdf(resume_html_file):
    from weasyprint import HTML
    logging.info("Generating PDF from HTML...")
    HTML(resume_html_file).write_pdf("resume.pdf")


