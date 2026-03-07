import termcolor
from utils import generate_pdf
from google import genai
import argparse
import yaml
import os
from jinja2 import Template
import subprocess

# Logo
os.system("clear")
print("""
  /\/\   __ _| |_ ___| |__   /\/\  _   _ 
 /    \ / _` | __/ __| '_ \ /    \| | | |
/ /\/\ \ (_| | || (__| | | / /\/\ \ |_| |
\/    \/\__,_|\__\___|_| |_\/    \/\__, |
                                   |___/ 
   __                                    
  /__\ ___  ___ _   _ _ __ ___   ___     
 / \/// _ \/ __| | | | '_ ` _ \ / _ \    
/ _  \  __/\__ \ |_| | | | | | |  __/    
\/ \_/\___||___/\__,_|_| |_| |_|\___|    
""")

parser = argparse.ArgumentParser(description='Generate LaTeX resume from YAML.')
parser.add_argument('--resume', type=str, default=None, help='Path to the resume yaml file')

JOB_DESCRIPTION = """
As a SDE at NetApp India R&D division, you will be responsible for development, Validation, implementation, and Operations of software across Big Data Engineering across both cloud and Onprem. You will be part of a highly skilled technical team named NetApp Active IQ.
Active IQ Platform/Datahub process 10 trillion data points per month with around 25 PBs of data in its data sources. This platform enables advanced AI and ML techniques to uncover opportunities to proactively protect and optimize NetApp storage and then provides the insights and actions to make it happen. We call this “actionable intelligence” and it leads to higher availability, improved security, and simplified administration
Your focus area will be around Data engineering related projects as a Data Engineer is responsible for development and operations of the microservices in Active IQ’s Big data platform.
This position requires an individual to be creative, team-oriented, technology savvy, driven to produce results and demonstrates the ability to working across teams
Your Responsibility
Build big data platform and Big Data solutions primarily based on open-source technologies that is fault-tolerant & scalable.
Interact with Active IQ engineering teams across geographies to leverage expertise and contribute to the tech community.
Deploy and monitor products on both Cloud and Onprem platforms
Work on technologies related to NoSQL, SQL and InMemory platform(s)
Develop and implement best-in-class monitoring processes to enable data applications meet SLAs
  Our Ideal Candidate
You have a deep interest and passion for technology.
You love writing and owning codes and enjoy working with people who will keep challenging you at every stage.
You have strong problem solving, analytic, decision- making and excellent communication with interpersonal skills. 
You are self-driven and motivated with the desire to work in a fast-paced, results-driven agile environment with varied responsibilities.
Education
0-2 years of Experience with Java, and Python to write data pipelines and data processing layers.
Strong in CS fundamentals, Unix shell scripting and Database Concepts
Good understanding of Data processing pipeline implementation, Kafka, Spark, NOSQL DB's especially MongoDB and SQL
Familiarity with GenAI, Agile concepts, Continuous Integration and Continuous Delivery
Working Knowledge in Linux Environment with containers (Docker & Kubernetes) is a plus"
"""

candidate_info = """
My Name is Himanshu Sardana
My Age is 19
I am a student studying in 2nd year @ Thapar University, Patiala
I am pursuing B.Tech in Computer Science and Engineering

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

client = genai.Client(api_key="AIzaSyAqFGfi9uiUXT6MiMkR01NbzuSYgy8RQEg")

response = client.models.generate_content(
    model="gemini-2.0-flash",
    contents= GENERATE_YAML_PROMPT + candidate_info + "\n\nHere's the job the candidiate is applying for, tune the resume for this job specifically. Do not add any skills the user may not have and hasn't explicitly mentioned or ones that you can gather from his projects or experience, no other skills, DO NOT LIE\n" + JOB_DESCRIPTION,
)

yaml_content = response.text
yaml_content = yaml_content.replace("```yaml", "").replace("```", "").strip()
print(termcolor.colored("Generated YAML content:", 'green'))

with open('resume.yaml', 'w') as f:
    f.write(yaml_content)

def generate_resume(resume_data):
    if not os.path.exists('resume_template.html'):
        print(termcolor.colored("Error: resume_template.html not found!", 'red'))
        exit(1)

    with open('resume_template.html', 'r') as f:
        template = Template(f.read())

    rendered = template.render(**resume_data)

    with open('resume_generated.html', 'w') as f:
        f.write(rendered)

    print(termcolor.colored("Resume generated successfully as resume_generated.html!", 'green'))

if __name__ == "__main__":
    args = parser.parse_args()

    if not args.resume or not os.path.exists(args.resume):
        print(termcolor.colored(f"Error: Resume file does not exist: {args.resume}", 'red'))
        exit(1)

    with open(args.resume, 'r') as f:
        resume_data = yaml.safe_load(f)

    print(termcolor.colored(f"Resume file parsed successfully.", 'green'))
    # print(resume_data)

    # FIX: pass parsed YAML, not file path!
    generate_resume(resume_data)
    generate_pdf("resume_generated.html")
    print(termcolor.colored("PDF generated successfully as resume.pdf!", 'green'))

