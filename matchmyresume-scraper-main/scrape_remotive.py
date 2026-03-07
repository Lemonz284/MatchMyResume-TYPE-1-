import requests
import re
import json

category = "software-dev"
URL = f"https://remotive.com/api/remote-jobs?category={category}"

response = requests.get(URL)
if response.status_code == 200:
    data = response.json()
    jobs = data.get("jobs", [])
    
    if jobs:
        for job in jobs:
            title = job.get("title")
            company = job.get("company_name")
            location = job.get("candidate_required_location")
            description = job.get("description")

            description = re.sub(r'<.*?>', '', description)
            
            print(f"Title: {title}")
            print(f"Company: {company}")
            print(f"Location: {location}")
            print(f"Description: {description[:200]}...")  # Print only first 200 chars
            print("="*50)
    else:
        print("[INFO] No jobs found.")
