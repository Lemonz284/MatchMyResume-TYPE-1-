from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from bs4 import BeautifulSoup
import time

# Set up Chrome options
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")  # helps avoid detection

service = Service("/usr/bin/geckodriver")  # Your geckodriver path
driver = webdriver.Firefox(options=options, service=service)

# 1. Go to LinkedIn login
driver.get("https://www.linkedin.com/login")

# 2. Pause to login manually
print("Please login manually...")
time.sleep(30)  # You get 30 seconds to login manually

# 3. Go to someone's profile
profile_url = "https://www.linkedin.com/in/example-profile/"
driver.get(profile_url)
time.sleep(5)

# 4. Get page source and parse
soup = BeautifulSoup(driver.page_source, 'html.parser')

# 5. Extract Name
try:
    name_tag = soup.find('h1')
    name = name_tag.text.strip()
    print("Name:", name)
except Exception as e:
    print("Couldn't extract name:", e)

# 6. Extract Experience Section
try:
    experience_section = soup.find('section', {'id': 'experience'})
    if experience_section:
        jobs = experience_section.find_all('li')
        for job in jobs:
            title_tag = job.find('span', {'class': 'mr1 t-bold'})
            company_tag = job.find('span', {'class': 't-14 t-normal'})
            if title_tag and company_tag:
                print(f"Title: {title_tag.text.strip()} at {company_tag.text.strip()}")
except Exception as e:
    print("Couldn't extract experiences:", e)

# 7. Close
driver.quit()

