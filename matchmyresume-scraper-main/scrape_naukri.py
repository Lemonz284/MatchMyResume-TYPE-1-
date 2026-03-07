from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd
import urllib.parse

options = Options()
# options.add_argument("--headless")  # <-- this makes it headless
service = Service("/usr/bin/geckodriver")  # Your geckodriver path

df = pd.DataFrame(columns=["Title", "Company", "Location", "Description"])

driver = webdriver.Firefox(service=service, options=options)
profession = "Software Engineer"
driver.get(f"https://www.naukri.com/ui-ux-jobs?k={urllib.parse.quote(profession)}")
time.sleep(5)

job_divs = driver.find_elements(By.CLASS_NAME, "cust-job-tuple")
print(f"Found {len(job_divs)} job divs.")

for index, job_div in enumerate(job_divs):
    try:
        title = job_div.find_element(By.CLASS_NAME, "title").text.strip()
        link = job_div.find_element(By.CLASS_NAME, "title").get_attribute("href")
        company = job_div.find_element(By.CLASS_NAME, "comp-name").text.strip()
        location = job_div.find_element(By.CLASS_NAME, "locWdth").text.strip()

        driver.execute_script("window.open('');")    # open new tab
        driver.switch_to.window(driver.window_handles[1])  # switch to new tab
        driver.get(link)

        try:
            job_description_elem = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[starts-with(@class, 'styles_JDC__')]"))
            )
            job_description = job_description_elem.text.strip()
        except Exception as e:
            print(f"[WARNING] Could not find job description: {e}")
            job_description = ""

        # Append to DataFrame
        df.loc[len(df)] = [title, company, location,  job_description ]

        # Close job tab and return to main tab
        driver.close()
        driver.switch_to.window(driver.window_handles[0])

        # print(f"Job #{index+1}")
        # print(f"Title: {title}")
        # print(f"Company: {company}")
        # print(f"Location: {location}")
        # print(f"Description: {job_description[:200]}...")  # Print only first 200 chars
        # print("="*50)
        print(f"[INFO] Job #{index+1} scraped successfully.")

        time.sleep(2)

    except Exception as e:
        print(f"[ERROR] Error while scraping job #{index+1}: {e}")
        continue

df.to_csv("naukri_jobs.csv", index=False)

driver.quit()

