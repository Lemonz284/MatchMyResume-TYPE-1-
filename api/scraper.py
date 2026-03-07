import requests
import logging
from bs4 import BeautifulSoup
import time
import pandas as pd
import urllib.parse

mode = "testing"
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

df = pd.DataFrame(columns=["title", "company", "location", "link", "Description", "skills"])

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
                "link": full_link,
                "job_description": job_description,
                "skills": skills_list
            }

            df.loc[len(df)] = internship_data

            results.append(internship_data)

            if testing:
                logging.info(f"Scraped internship {i}: {title} at {company}")

        except Exception as e:
            logging.error(f"Error scraping internship {i}: {e}")
            continue

    df.to_csv("internships.csv", index=False)
    return results


def scrape_naukri(position):
    logging.info(f"Starting scrape for position: {position}")
    
    encoded_position = urllib.parse.quote(position)
    BASE_URL = f"https://www.naukri.com/{encoded_position}-jobs?k={encoded_position}"
    
    logging.info(f"Encoded URL: {BASE_URL}")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/58.0.3029.110 Safari/537.3"
    }
    
    try:
        response = requests.get(BASE_URL, headers=headers, allow_redirects=True, timeout=10)
        logging.info(f"Response Status Code: {response.status_code}")
        
        if response.status_code == 200:
            logging.info("Successfully fetched the page!")
        else:
            logging.warning(f"Received unexpected status code: {response.status_code}")
        
    except requests.RequestException as e:
        logging.error(f"Request failed: {e}")


print(scrape_internshala("machine learning", testing=True))
