from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import os
import time
import json as pyjson
import pandas as pd
from dotenv import load_dotenv


load_dotenv()

# Optional: Google GenAI client
try:
    from google import generativeai as genai
except Exception:
    genai = None

# Twilio WhatsApp client
try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except Exception:
    TWILIO_AVAILABLE = False
    print("Warning: Twilio not available. Install with: pip install twilio")

# ML Matcher module
try:
    from ml_matcher import match_jobs_from_yaml, match_jobs_with_resume
    ML_MATCHER_AVAILABLE = True
except Exception as e:
    print(f"Warning: ML matcher not available: {e}")
    ML_MATCHER_AVAILABLE = False

# Job Scraper module
try:
    from job_scraper import scrape_all_sources, save_jobs_to_csv
    SCRAPER_AVAILABLE = True
except Exception as e:
    print(f"Warning: Job scraper not available: {e}")
    SCRAPER_AVAILABLE = False

app = Flask(__name__)
CORS(app)

sId = os.getenv("TWILLIO_SID")
twiliotoken = os.getenv("TWILLIO_AUTH_TKN")
if not sId or not twiliotoken:
    print("Sid and session token not found")

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', sId)
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', twiliotoken)
TWILIO_WHATSAPP_FROM = os.environ.get('TWILIO_WHATSAPP_FROM', 'whatsapp:+14155238886')

@app.route("/api/logs")
def get_logs():
    import json
    # read the logs from the file
    log_path = os.path.join(os.path.dirname(__file__), "generated_resumes.log")
    if not os.path.exists(log_path):
        # Return an empty list if logs don't exist yet
        return jsonify([])

    with open(log_path, "r", encoding="utf-8") as f:
        try:
            content = json.loads(f.read())
        except Exception:
            content = []
        return jsonify(content)


@app.route("/resumes/<path:filename>")
def get_resume(filename: str):
    """Serve generated PDF resumes from the ../resumes folder."""
    resumes_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "resumes"))
    return send_from_directory(resumes_dir, filename, as_attachment=False)


@app.route("/api/jobs")
def get_jobs():
    """Return scraped jobs from CSVs if available (lightweight aggregator for demo)."""
    import csv
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    candidates = [
        os.path.join(base_dir, "internships.csv"),
        os.path.join(base_dir, "naukri_jobs.csv"),
        os.path.join(os.path.dirname(__file__), "internships.csv"),
    ]

    jobs = []
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        jobs.append(row)
            except Exception:
                # ignore malformed files for demo
                continue
    return jsonify(jobs)


@app.route("/api/enrich", methods=["POST"])
def enrich():
    """Generate interview questions and areasOfInterest using Google GenAI (server-side).

    Expects JSON body: {"job_description": str, "yaml_content": str}
    Returns: {"questions": [...], "areasOfInterest": [...], "model": "gemini-2.0-flash"}
    """
    if genai is None:
        return jsonify({
            "error": "google-genai library not installed on server",
        }), 500

    data = request.get_json(silent=True) or {}
    job_description = data.get("job_description", "")
    yaml_content = data.get("yaml_content", "")

    api_key = os.environ.get("GOOGLE_GENAI_API_KEY") or os.environ.get("GENAI_API_KEY")
    
    if not api_key:
        print("GEMINI API NOT FOUND")
    
    # if not api_key or api_key == "YOUR_API_KEY_HERE":
    #     return jsonify({"error": "Missing GOOGLE_GENAI_API_KEY (or GENAI_API_KEY) env var on server"}), 500

    try:
        genai.configure(api_key=api_key)
        print(f"[DEBUG] Configured API key: {api_key[:20]}...")
        model = genai.GenerativeModel('gemini-2.0-flash')
        print(f"[DEBUG] Using model: gemini-2.0-flash")
    except Exception as e:
        print(f"[ERROR] Failed to configure Gemini API: {e}")
        return jsonify({"error": f"Failed to initialize Gemini API: {str(e)}"}), 500

    prompt = (
        f"Here are the details of the job application: {job_description}\n\n"
        f"Here's the resume of the candidate: {yaml_content}\n\n"
        "Generate a JSON object with two arrays:\n"
        "1. 'questions': 5 specific interview questions that relate to the job description and candidate's resume\n"
        "2. 'areasOfInterest': 6 key technical areas that the interview might focus on\n\n"
        "Format: {\"questions\": [...], \"areasOfInterest\": [...]}"
    )

    # Simple retry with exponential backoff for 429s
    attempts = 0
    max_attempts = 3
    last_err = None
    while attempts < max_attempts:
        try:
            print(f"[DEBUG] Attempt {attempts + 1}/{max_attempts} - Making API request...")
            resp = model.generate_content(prompt)
            print(f"[DEBUG] API request successful!")
            text = resp.text or ""
            clean = text.replace("```json", "").replace("```", "").strip()
            try:
                parsed = pyjson.loads(clean)
            except Exception:
                # try to extract JSON substring if extra text
                start = clean.find("{")
                end = clean.rfind("}")
                if start != -1 and end != -1 and end > start:
                    parsed = pyjson.loads(clean[start:end+1])
                else:
                    parsed = {"questions": [], "areasOfInterest": []}

            return jsonify({
                "questions": parsed.get("questions", [])[:5],
                "areasOfInterest": parsed.get("areasOfInterest", [])[:6],
                "model": "gemini-2.0-flash",
            })
        except Exception as e:
            last_err = str(e)
            print(f"[ERROR] API request failed: {last_err}")
            
            # Check for quota exceeded
            if "quota" in last_err.lower() or "exceeded your current quota" in last_err.lower():
                return jsonify({
                    "error": "Daily API quota exceeded (200 requests/day). Please wait until tomorrow or use a new API key.",
                    "details": "Free tier limit: 200 requests per day. Get a new key at https://aistudio.google.com/app/apikey"
                }), 429
            
            # naive 429 detection
            if "429" in last_err or "RATE_LIMIT" in last_err or "RESOURCE_EXHAUSTED" in last_err:
                attempts += 1
                print(f"[DEBUG] Rate limit detected, waiting {1.5 * attempts} seconds...")
                time.sleep(1.5 * attempts)
                continue
            print(f"[ERROR] Non-retryable error, aborting")
            break

    print(f"[ERROR] All attempts failed. Last error: {last_err}")
    return jsonify({"error": "GenAI request failed", "details": last_err}), 502


@app.route("/api/match-jobs", methods=["POST"])
def match_jobs():
    """
    Match jobs with a resume using ML-based similarity scoring.
    
    Expects JSON body: {
        "resume_yaml": str (optional),
        "resume_text": str (optional),
        "top_k": int (optional, default 20),
        "skill_weight": float (optional, default 0.7),
        "description_weight": float (optional, default 0.3)
    }
    
    Returns: {
        "matched_jobs": [...],
        "total_jobs": int,
        "top_k": int
    }
    """
    if not ML_MATCHER_AVAILABLE:
        return jsonify({
            "error": "ML matcher module not available. Please install required dependencies.",
        }), 500

    data = request.get_json(silent=True) or {}
    resume_yaml = data.get("resume_yaml", "")
    resume_text = data.get("resume_text", "")
    top_k = data.get("top_k", 20)
    skill_weight = data.get("skill_weight", 0.7)
    description_weight = data.get("description_weight", 0.3)

    # Load jobs from CSVs
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    candidates = [
        os.path.join(base_dir, "internships.csv"),
        os.path.join(base_dir, "naukri_jobs.csv"),
        os.path.join(os.path.dirname(__file__), "internships.csv"),
    ]

    frames = []
    for path in candidates:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path)
                frames.append(df)
            except Exception as e:
                print(f"Failed to read {path}: {e}")
                continue

    if not frames:
        return jsonify({
            "error": "No job data found. Please ensure CSV files exist.",
            "matched_jobs": [],
            "total_jobs": 0,
            "top_k": top_k
        }), 404

    jobs_df = pd.concat(frames, ignore_index=True)

    # Normalize column names
    if "job_description" in jobs_df.columns and "Description" not in jobs_df.columns:
        jobs_df["Description"] = jobs_df["job_description"]
    if "company" not in jobs_df.columns and "Company" in jobs_df.columns:
        jobs_df["company"] = jobs_df["Company"]
    if "title" not in jobs_df.columns and "Title" in jobs_df.columns:
        jobs_df["title"] = jobs_df["Title"]
    if "Title" not in jobs_df.columns and "title" in jobs_df.columns:
        jobs_df["Title"] = jobs_df["title"]

    try:
        # Match jobs
        if resume_yaml:
            matched_df = match_jobs_from_yaml(
                resume_yaml,
                jobs_df,
                skill_weight=skill_weight,
                description_weight=description_weight
            )
        elif resume_text:
            matched_df = match_jobs_with_resume(
                resume_text,
                jobs_df,
                skill_weight=skill_weight,
                description_weight=description_weight
            )
        else:
            return jsonify({
                "error": "Either 'resume_yaml' or 'resume_text' must be provided",
            }), 400

        # Get top K results
        top_matches = matched_df.head(top_k)

        # Convert to JSON-serializable format
        matched_jobs = []
        for _, row in top_matches.iterrows():
            job_dict = {
                "title": str(row.get("Title", row.get("title", ""))),
                "company": str(row.get("company", row.get("Company", ""))),
                "location": str(row.get("location", row.get("Location", ""))),
                "link": str(row.get("link", row.get("Link", ""))),
                "description": str(row.get("Description", row.get("job_description", ""))),
                "skills": str(row.get("skills", row.get("Skills", ""))),
                "skill_similarity_percentage": float(row.get("Skill Similarity Percentage", 0.0)),
                "description_similarity_percentage": float(row.get("Description Similarity Percentage", 0.0)),
                "final_score": float(row.get("Final Score", 0.0))
            }
            matched_jobs.append(job_dict)

        return jsonify({
            "matched_jobs": matched_jobs,
            "total_jobs": len(matched_df),
            "top_k": top_k
        })

    except Exception as e:
        return jsonify({
            "error": f"Error matching jobs: {str(e)}",
        }), 500


@app.route("/api/scrape-jobs", methods=["POST"])
def scrape_jobs():
    """
    Scrape jobs from multiple sources.
    
    Expects JSON body: {
        "interests": ["machine learning", "web development"],  // Optional
        "max_per_source": 10,  // Optional, default 10
        "sources": ["internshala", "remotive"]  // Optional, defaults to all
    }
    
    Returns: {
        "success": bool,
        "jobs_scraped": int,
        "message": str
    }
    """
    if not SCRAPER_AVAILABLE:
        return jsonify({
            "success": False,
            "error": "Job scraper module not available. Please install required dependencies.",
        }), 500

    try:
        data = request.get_json(silent=True) or {}
        interests = data.get("interests", ["machine learning", "web development", "software development"])
        max_per_source = data.get("max_per_source", 10)
        
        # Scrape jobs
        jobs_df = scrape_all_sources(interests=interests, max_per_source=max_per_source)
        
        if jobs_df.empty:
            return jsonify({
                "success": False,
                "jobs_scraped": 0,
                "message": "No jobs were scraped. Please check your internet connection and try again."
            }), 200
        
        # Save to CSV files
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        api_dir = os.path.dirname(__file__)
        
        # Save to main directory
        main_csv = os.path.join(base_dir, "internships.csv")
        save_jobs_to_csv(jobs_df, main_csv)
        
        # Also save to API directory
        api_csv = os.path.join(api_dir, "internships.csv")
        save_jobs_to_csv(jobs_df, api_csv)
        
        return jsonify({
            "success": True,
            "jobs_scraped": len(jobs_df),
            "message": f"Successfully scraped {len(jobs_df)} jobs from multiple sources."
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error scraping jobs: {str(e)}",
        }), 500


@app.route("/api/generate-resume", methods=["POST"])
def generate_resume():
    """
    Generate a tailored resume for a specific job.
    
    Expects JSON body: {
        "candidate_info": str,
        "job_description": str,
        "company_name": str
    }
    
    Returns: {
        "success": bool,
        "pdf_url": str (optional),
        "yaml_content": str (optional),
        "error": str (optional)
    }
    """
    if genai is None:
        return jsonify({
            "success": False,
            "error": "google-genai library not installed on server",
        }), 500

    data = request.get_json(silent=True) or {}
    candidate_info = data.get("candidate_info", "")
    job_description = data.get("job_description", "")
    company_name = data.get("company_name", "Unknown")

    if not candidate_info or not job_description:
        return jsonify({
            "success": False,
            "error": "Both 'candidate_info' and 'job_description' are required"
        }), 400

    # Try environment variables first, then fallback to hardcoded key
    api_key = os.environ.get("GOOGLE_GENAI_API_KEY") or os.environ.get("GENAI_API_KEY")
    
    # TEMPORARY: Hardcoded API key (replace with your new key)
    if not api_key:
        api_key = "AIzaSyCh4Fj6fh0TIjUSZYSSkVxY6F7QM_7mabw"  # Replace this with your actual API key
    
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        return jsonify({
            "success": False,
            "error": "Missing GOOGLE_GENAI_API_KEY. Please set the API key in main.py"
        }), 500

    try:
        from jinja2 import Template
        import yaml as pyyaml
        
        # Generate YAML prompt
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

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')

        prompt = (
            GENERATE_YAML_PROMPT + candidate_info + 
            "\n\nHere's the job the candidate is applying for, tune the resume for this job specifically. "
            "Do not add any skills the user may not have and hasn't explicitly mentioned or ones that you can gather from his projects or experience, no other skills, But you can add soft skills that you think is suitable for that job \n"
            + job_description
        )

        # Retry logic for rate limits
        max_retries = 3
        retry_delay = 2  # Start with 2 seconds
        last_error = None
        
        for attempt in range(max_retries):
            try:
                response = model.generate_content(prompt)
                yaml_content = response.text
                yaml_content = yaml_content.replace("```yaml", "").replace("```", "").strip()
                break  # Success, exit retry loop
                
            except Exception as e:
                last_error = str(e)
                error_lower = last_error.lower()
                
                # Check if it's a rate limit error (429)
                if "429" in last_error or "resource_exhausted" in error_lower or "quota" in error_lower:
                    # Extract retry delay from error if available
                    import re
                    retry_match = re.search(r'retry in (\d+\.?\d*)', last_error)
                    if retry_match:
                        suggested_delay = float(retry_match.group(1))
                        retry_delay = min(suggested_delay, 60)  # Cap at 60 seconds
                    
                    if attempt < max_retries - 1:
                        print(f"Rate limit hit, retrying in {retry_delay} seconds... (attempt {attempt + 1}/{max_retries})")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                        continue
                    else:
                        # Last attempt failed
                        return jsonify({
                            "success": False,
                            "error": "API rate limit exceeded. You've reached the free tier limit (200 requests/day). Please try again later or upgrade your API plan.",
                            "details": "The Gemini API free tier allows 200 requests per day. Please wait before generating more resumes."
                        }), 429
                else:
                    # Non-rate-limit error, don't retry
                    raise
        
        if 'yaml_content' not in locals():
            return jsonify({
                "success": False,
                "error": f"Failed to generate resume after {max_retries} attempts",
                "details": last_error
            }), 500

        # Parse YAML
        resume_data = pyyaml.safe_load(yaml_content)
        
        # Validate that resume_data has required fields
        if not resume_data or not isinstance(resume_data, dict):
            return jsonify({
                "success": False,
                "error": "Failed to parse resume YAML. The generated content might be invalid."
            }), 500
            
        # Check for required fields
        required_fields = ['name', 'contact', 'skills', 'experience', 'education']
        missing_fields = [field for field in required_fields if field not in resume_data]
        if missing_fields:
            return jsonify({
                "success": False,
                "error": f"Resume data is missing required fields: {', '.join(missing_fields)}"
            }), 500

        # Load and render HTML template
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        template_path = os.path.join(base_dir, "resume_template.html")
        
        if not os.path.exists(template_path):
            return jsonify({
                "success": False,
                "error": "resume_template.html not found in project directory"
            }), 500

        with open(template_path, 'r', encoding='utf-8') as f:
            template = Template(f.read())

        # Add default values for optional fields to prevent template errors
        resume_data.setdefault('title', 'Professional')
        resume_data.setdefault('summary', '')
        resume_data.setdefault('projects', [])
        resume_data.setdefault('languages', [])
        
        rendered_html = template.render(**resume_data)

        # Save HTML
        generated_html_file = f"resume_generated_{company_name}.html"
        html_path = os.path.join(base_dir, generated_html_file)
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(rendered_html)

        # Generate PDF using pdfkit
        generated_pdf_file = f"resume_{company_name}.pdf"
        resumes_dir = os.path.join(base_dir, "resumes")
        os.makedirs(resumes_dir, exist_ok=True)
        pdf_path = os.path.join(resumes_dir, generated_pdf_file)

        pdf_generated = False
        pdf_error = None
        try:
            import pdfkit
            # Configure pdfkit with wkhtmltopdf path
            config = pdfkit.configuration(wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
            pdfkit.from_file(html_path, pdf_path, configuration=config)
            pdf_generated = True
            print(f"✓ PDF generated successfully: {pdf_path}")
        except Exception as e:
            pdf_error = str(e)
            print(f"✗ PDF generation failed: {e}")
            print(f"   Make sure wkhtmltopdf is installed: https://wkhtmltopdf.org/downloads.html")
            # Continue without PDF if pdfkit fails

        # Update logs
        log_path = os.path.join(os.path.dirname(__file__), "generated_resumes.log")
        logs = []
        if os.path.exists(log_path):
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    logs = pyjson.loads(f.read())
            except Exception:
                logs = []

        logs.append({
            "job_description": job_description,
            "company_name": company_name,
            "yaml_content": yaml_content,
            "pdf_filename": generated_pdf_file,
            "pdf_generated": pdf_generated,
            "pdf_error": pdf_error if not pdf_generated else None,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

        with open(log_path, "w", encoding="utf-8") as f:
            f.write(pyjson.dumps(logs, indent=2))

        result = {
            "success": True,
            "pdf_url": f"/resumes/{generated_pdf_file}" if pdf_generated else None,
            "yaml_content": yaml_content,
            "company_name": company_name
        }
        
        if not pdf_generated:
            result["warning"] = f"PDF generation failed: {pdf_error}"
            
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error generating resume: {str(e)}"
        }), 500


@app.route("/api/send-whatsapp-alert", methods=["POST"])
def send_whatsapp_alert():
    """
    Send WhatsApp alert for top matched jobs.
    
    Expects JSON body: {
        "phone_number": str (with country code, e.g., "+919773800601"),
        "top_jobs": [job1, job2] (array of top 2 matched jobs)
    }
    """
    if not TWILIO_AVAILABLE:
        return jsonify({
            "error": "Twilio not available. Install with: pip install twilio"
        }), 500

    data = request.get_json(silent=True) or {}
    phone_number = data.get("phone_number", "")
    top_jobs = data.get("top_jobs", [])

    if not phone_number:
        return jsonify({"error": "phone_number is required"}), 400
    
    if not top_jobs or len(top_jobs) == 0:
        return jsonify({"error": "No jobs provided"}), 400

    # Format WhatsApp number
    if not phone_number.startswith("whatsapp:"):
        phone_number = f"whatsapp:{phone_number}"

    try:
        # Create Twilio client
        client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        # Format message for top 2 jobs
        message_text = "🚀 *MatchMyResume - Job Alert*\n"
        message_text += "━━━━━━━━━━━━━━━━━━━━\n\n"
        message_text += "🎯 Your Top Job Matches:\n\n"
        
        for idx, job in enumerate(top_jobs[:2], 1):
            title = job.get("title", "N/A")
            company = job.get("company", "N/A")
            score = job.get("final_score", 0)
            skill_sim = job.get("skill_similarity_percentage", 0)
            desc_sim = job.get("description_similarity_percentage", 0)
            link = job.get("link", "")
            
            message_text += f"*{idx}. {title}*\n"
            message_text += f"🏢 Company: {company}\n"
            message_text += f"📊 Match Score: {score}%\n"
            message_text += f"💼 Skills: {skill_sim}% | 📝 Description: {desc_sim}%\n"
            if link:
                message_text += f"🔗 {link}\n"
            message_text += "\n"
        
        message_text += "━━━━━━━━━━━━━━━━━━━━\n"
        message_text += "✨ _Powered by MatchMyResume AI_\n"
        message_text += "🔔 Visit dashboard for more matches!"

        # Send WhatsApp message
        twilio_message = client.messages.create(
            from_=TWILIO_WHATSAPP_FROM,
            body=message_text,
            to=phone_number
        )

        return jsonify({
            "success": True,
            "message": "WhatsApp alert sent successfully!",
            "message_sid": twilio_message.sid,
            "jobs_sent": len(top_jobs[:2])
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to send WhatsApp message: {str(e)}"
        }), 500


@app.route("/api/parse-pdf", methods=["POST"])
def parse_pdf():
    """
    Parse PDF file and extract text.
    Expects multipart/form-data with 'file' field containing the PDF.
    """
    try:
        import PyPDF2
    except ImportError:
        return jsonify({
            "success": False,
            "error": "PyPDF2 not installed. Install with: pip install PyPDF2"
        }), 500
    
    if 'file' not in request.files:
        return jsonify({
            "success": False,
            "error": "No file provided"
        }), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({
            "success": False,
            "error": "No file selected"
        }), 400
    
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({
            "success": False,
            "error": "Only PDF files are supported"
        }), 400
    
    try:
        # Read PDF and extract text
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n\n"
        
        text = text.strip()
        
        if not text:
            return jsonify({
                "success": False,
                "error": "No text content found in PDF. The PDF might be image-based or encrypted."
            }), 400
        
        return jsonify({
            "success": True,
            "text": text,
            "num_pages": len(pdf_reader.pages),
            "char_count": len(text)
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Failed to parse PDF: {str(e)}"
        }), 500


@app.route("/")
def index():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "service": "MatchMyResume API",
        "endpoints": {
            "GET /api/logs": "Get generated resume logs",
            "GET /api/jobs": "Get scraped jobs",
            "POST /api/match-jobs": "Match jobs with resume",
            "POST /api/scrape-jobs": "Scrape new jobs",
            "POST /api/generate-resume": "Generate tailored resume for a job",
            "POST /api/enrich": "Enrich resume with interview questions",
            "POST /api/send-whatsapp-alert": "Send WhatsApp alert for top jobs",
            "POST /api/parse-pdf": "Parse PDF file and extract text"
        }
    })


if __name__ == "__main__":
    # Use debug=False to avoid reloader issues with Python 3.13
    app.run(port=5000, debug=False, use_reloader=False)