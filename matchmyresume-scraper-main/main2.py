import os
import yaml
import termcolor
from google import genai
from jinja2 import Template
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO)

logs = []

# Prompt copied locally to avoid importing main.py (which has side effects and selenium dependency through utils)
GENERATE_YAML_PROMPT = """
You are an AI assistant tasked with generating a resume in YAML format based on user-provided information fine-tuned for a given Job Description.

Your goal is to take the user's raw information and structure it according to the following YAML schema:

```yaml
name: string
title: string

contact:
    email: string
    phone: string
    location: string
    links:
        - label: string # e.g., LinkedIn, GitHub
            url: string

summary: string # Multi-line text using |

skills:
    - string # List of skills, maximum and minimum of 6 skills (choose the most relevant skills)

experience:
    - role: string
        company: string
        dates: string # e.g., "YYYY-MM – Present" or "YYYY-MM – YYYY-MM"
        responsibilities:
            - string # List of responsibilities

projects:
    # Mention only a maximum of 2 projects (choose the most relevant ones)
    - name: string
        dates: string # Optional, e.g., "YYYY-MM – YYYY-MM"
        responsibilities:
            - string # List of project details/responsibilities

education:
    - degree: string
        institution: string
        dates: string # e.g., "YYYY-MM – YYYY-MM"

languages:
    - string # List of languages and proficiency (optional)

Use the following user information to populate the YAML file. Extract the relevant details and map them to the fields in the schema. For sections like 'experience' and 'projects', format the details as bullet points under 'responsibilities'.

**BE EXTREMELY VERBOSE AND DETAILED** in your response. Ensure that the generated text is wordy and descriptive (everything except the projects, keep it to the point), providing a comprehensive overview of the user's qualifications and experiences. You will also be provided a job description, reorder the skills and projects according to their relevance to the job description.

User Information:
[Insert user's resume information here, e.g., raw text, bullet points, etc.]

Task:
Generate the complete YAML file based on the schema and the provided user information. Ensure the YAML is correctly formatted.

"""

def generate_resume_for_company(candidate_info: str, job_description: str, company_name: str):
    api_key = os.environ.get("GOOGLE_GENAI_API_KEY") or os.environ.get("GENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GOOGLE_GENAI_API_KEY (or GENAI_API_KEY). Set it before running main2.py.")
    client = genai.Client(api_key=api_key)

    prompt = (
        GENERATE_YAML_PROMPT + candidate_info + 
        "\n\nHere's the job the candidate is applying for, tune the resume for this job specifically. "
        "Do not add any skills the user may not have and hasn't explicitly mentioned or ones that you can gather from his projects or experience, no other skills, DO NOT LIE\n"
        + job_description
    )

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )

    yaml_content = response.text
    yaml_content = yaml_content.replace("```yaml", "").replace("```", "").strip()

    print(termcolor.colored("Generated YAML content.", 'green'))

    # 4. Parse YAML
    resume_data = yaml.safe_load(yaml_content)

    # 5. Load and Render HTML Template
    if not os.path.exists('resume_template.html'):
        raise FileNotFoundError("resume_template.html not found!")

    with open('resume_template.html', 'r') as f:
        template = Template(f.read())

    rendered_html = template.render(**resume_data)

    generated_html_file = f"resume_generated_{company_name}.html"
    generated_pdf_file = f"resume_{company_name}.pdf"

    with open(generated_html_file, 'w') as f:
        f.write(rendered_html)

    print(termcolor.colored(f"HTML resume generated as {generated_html_file}.", 'green'))

    log_data = {
        "job_description": job_description,
        "company_name": company_name,
        "yaml_content": yaml_content
    }

    logs.append(log_data)

    generate_pdf(generated_html_file, output_filename=generated_pdf_file)
    print(termcolor.colored(f"PDF resume generated successfully as {generated_pdf_file}!", 'green'))


def generate_pdf(html_file, output_filename="resume.pdf"):
    try:
        from weasyprint import HTML
    except Exception as e:
        logging.error("WeasyPrint is not installed or failed to import: %s", e)
        logging.error("Skipping PDF generation. Install with: pip install weasyprint")
        return
    # Ensure output directory exists
    os.makedirs("resumes", exist_ok=True)
    HTML(html_file).write_pdf("resumes/" + output_filename)

candidate_info = """
My Name is Himanshu Sardana
My Age is 19
I am a student studying in 2nd year @ Thapar University, Patiala
I am pursuing B.Tech in Computer Science and Engineering

I did my schooling from Father Agnel School, New Delhi 

My email is himanshusardana2005@gmail.com
My phone number is +91 9899004405
My github profile is: https://github.com/HimanshuSardana
My LinkedIn profile is: https://www.linkedin.com/in/himanshusardana/
My Twitter profile is: https://twitter.com/HimanshuSardana

My skills are:
Python
JavaScript
TypeScript
Next.js
React.js
Node.js
Express.js
Web Scraping

I am working as a mobile developer at a startup called "SageAI" for 1 month (March 2025 - Present), using react native to build the frontend and express.js and nest.js for the backend.

A few of my projects are:
1. A manga downloader that scrapes mangafox and mangaplus and downloads the manga in pdf format. Using python and beautifulsoup4.
2. A trainer for Hollow Knight, a game that helps you to get all the charms and upgrades in the game. Using python and pyautogui.
3. A web app that connects with WhatsApp and helps you monitor your daily Blood Pressure and suggests further steps. Using Next.js, Supabase, and Twilio.
4. A web app that allows job recruiters to list jobs with their requirements, it then generates a test for the candidates and evaluates them. Using Next.js, Supabase, and Gemini API.

I am fluent in English and Hindi and know a bit of french (conversational)
"""

# generate_resume_for_company(candidate_info, JOB_DESCRIPTION, "Meta")

df = pd.read_csv("Web Development_internshala.csv")

for index, row in df.iterrows():
    job_description = row['Job Description']
    company_name = row['Company']
    generate_resume_for_company(candidate_info, job_description, company_name)
    with open("api/generated_resumes.log", "w") as f:
        import json
        f.write(json.dumps(logs))

    print(termcolor.colored(f"Resume generated for {company_name} successfully!", 'green'))


