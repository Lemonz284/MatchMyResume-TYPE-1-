"""
ML-based Job Matching Module
Extracts skills from resumes and matches them with job descriptions using sentence transformers.
"""

import pandas as pd
import re
import csv
import os
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer, util
import PyPDF2

# Predefined skills list
SKILLS_LIST = [
    # Programming Languages
    'Python', 'Java', 'C++', 'C#', 'JavaScript', 'TypeScript', 'Go', 'Rust', 'Kotlin', 'Swift', 'Ruby', 'PHP', 'Scala', 'Perl', 'R', 'Matlab',

    # Web Development
    'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Next.js', 'Node.js', 'Django', 'Flask', 'Express.js', 'Spring Boot', 'ASP.NET', 'Laravel',

    # Machine Learning / Data Science / AI
    'Machine Learning', 'Deep Learning', 'Artificial Intelligence', 'Computer Vision', 'NLP', 'TensorFlow', 'PyTorch', 
    'Keras', 'Scikit-Learn', 'OpenCV', 'Hugging Face', 'Transformers', 'XGBoost', 'LightGBM', 'Pandas', 'NumPy', 'Matplotlib', 'Seaborn',
    'Artificial Intelligence Markup Language', 'Language Model', 'Claude', 'ChatGPT', 'Gemini',

    # Databases
    'MySQL', 'PostgreSQL', 'MongoDB', 'SQLite', 'Oracle', 'Redis', 'Cassandra', 'Elasticsearch', 'Firebase', 'Firestore', 'MS SQL Server', 'DynamoDB',

    # Cloud Platforms
    'AWS', 'Amazon Web Services', 'Azure', 'Google Cloud', 'GCP', 'Google Cloud Platforms (GCP)', 'IBM Cloud', 'Heroku', 'DigitalOcean',

    # DevOps / Tools
    'Docker', 'Kubernetes', 'Jenkins', 'Git', 'GitHub', 'Bitbucket', 'Terraform', 'Ansible', 'Prometheus', 'Grafana', 'CI/CD', 'Agile',
    'Power BI', 'Tableau', 'Microsoft 365', 'Microsoft PowerApps', 'MS-Word', 'MS-Office', 'MS-Excel',

    # Mobile App Development
    'Android', 'iOS', 'Flutter', 'React Native', 'SwiftUI', 'Xamarin',

    # UI/UX / Design
    'Figma', 'Adobe XD', 'Adobe Photoshop', 'Illustrator', 'Sketch', 'UI & UX Design',

    # Cybersecurity
    'Ethical Hacking', 'Penetration Testing', 'Wireshark', 'Nmap', 'Burp Suite', 'Kali Linux',

    # Big Data
    'Hadoop', 'Spark', 'Kafka', 'Hive', 'Airflow',

    # Content Creation / Writing
    'Content Writing', 'Blogging', 'Creative Writing', 'Content Editing', 'Search Engine Optimization (SEO)', 'Google Analytics', 'English Proficiency (Spoken)', 'English Proficiency (Written)',

    # Project Management / Soft Skills
    'Business Analysis', 'Project Management', 'Scrum Master', 'Agile Methodology', 'Effective Communication',

    # Certifications and Other
    'Certificate', 'Letter of Recommendation', 'Flexible work hours', '5 days a week', 'Free snacks & beverages', 'Job offer', 'Informal dress code'
]

# Extra "Common Skills" to inject for better extraction
EXTRA_COMMON_SKILLS_TEXT = (
    "Content Writing, Blogging, Creative Writing, Content Editing, "
    "Google Analytics, English Proficiency (Spoken), English Proficiency (Written), "
    "Project Management, Effective Communication, "
    "Certificate, Letter of Recommendation, Flexible work hours, 5 days a week, Free snacks & beverages, Job offer, Informal dress code"
)

# Critical skills for role matching
CRITICAL_SKILLS = {
    "data scientist": ["python", "machine learning"],
    "data analyst": ["sql", "data analysis"],
    "ui/ux designer": ["figma", "wireframing"],
    "frontend developer": ["html", "css", "javascript"],
    "backend developer": ["python", "java", "database"],
    "full stack developer": ["javascript", "node.js"],
    "golang developer": ["go"],
    "python developer": ["python"],
    "game developer": ["c++", "unity"],
    "wordpress": ["wordpress"],
    "devops engineer": ["docker", "kubernetes"],
    "mobile developer": ["flutter", "react native"]
}

# Global model instance (loaded once)
_model = None

def get_model():
    """Lazy load the sentence transformer model."""
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF file."""
    text = ""
    with open(pdf_path, 'rb') as file:
        pdf = PyPDF2.PdfReader(file)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    return text


def find_skills(text: str) -> List[str]:
    """Find skills from text based on predefined skills list."""
    found_skills = []
    text_lower = text.lower()
    for skill in SKILLS_LIST:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    return found_skills


def extract_skills_from_text(text: str) -> Tuple[List[str], str]:
    """
    Extract skills from text and return both skills list and full description.
    
    Args:
        text: Resume text content
        
    Returns:
        Tuple of (skills_list, full_description)
    """
    # Add extra common skills text for better matching
    text += EXTRA_COMMON_SKILLS_TEXT
    skills = find_skills(text)
    return skills, text


def clean_skills(skill_text: str) -> List[str]:
    """Clean and normalize skills text."""
    if pd.isna(skill_text):
        return []
    skill_text = re.sub(r'[\[\]\'"]', '', str(skill_text))
    return [skill.strip().lower() for skill in skill_text.split(',') if skill.strip()]


def identify_role(title: str) -> Optional[str]:
    """Flexible role identification with common variations."""
    title = title.lower()
    variations = {
        "wordpress": ["wordpress", "wp developer"],
        "golang": ["golang", "go developer", "go lang"],
        "devops": ["devops", "cloud engineer"],
        "mobile": ["mobile", "flutter", "react native"]
    }
    for role, terms in variations.items():
        if any(term in title for term in terms):
            return role
    for role in CRITICAL_SKILLS:
        if role in title:
            return role
    return None


def calculate_skill_similarity(resume_skills: List[str], job_skills_text: str, job_title: str) -> float:
    """
    Skill-based matching with critical skill requirement.
    
    Returns:
        Similarity score between 0 and 1
    """
    job_skills = clean_skills(job_skills_text)
    role = identify_role(job_title)
    
    if not role:
        if not job_skills:
            return 0.0
        matches = sum(1 for skill in job_skills if skill in resume_skills)
        return matches / len(job_skills) if job_skills else 0.0
    
    critical_skills = CRITICAL_SKILLS.get(role, [])
    for skill in critical_skills:
        if skill not in resume_skills:
            return 0.0  # Critical skill missing
    
    all_skills = critical_skills + job_skills
    if not all_skills:
        return 0.0
    matches = sum(1 for skill in all_skills if skill in resume_skills)
    return matches / len(all_skills)


def calculate_description_similarity(resume_description: str, job_descriptions: List[str]) -> List[float]:
    """
    Description-based semantic similarity using sentence transformer.
    
    Returns:
        List of similarity scores (0-1) for each job description
    """
    model = get_model()
    resume_embedding = model.encode(resume_description, convert_to_tensor=True)
    job_embeddings = model.encode(job_descriptions, convert_to_tensor=True)
    cosine_scores = util.cos_sim(resume_embedding, job_embeddings)
    return cosine_scores[0].cpu().numpy().tolist()



def match_jobs_with_resume(
    resume_text: str,
    jobs_df: pd.DataFrame,
    skill_weight: float = 0.7,
    description_weight: float = 0.3
) -> pd.DataFrame:
    """
    Match jobs with a resume and return scored results.
    
    Args:
        resume_text: Full resume text content
        jobs_df: DataFrame with job listings (must have 'Title', 'Description', and optionally 'Skills')
        skill_weight: Weight for skill similarity (default 0.7)
        description_weight: Weight for description similarity (default 0.3)
        
    Returns:
        DataFrame with added similarity columns, sorted by final score
    """
    # Extract skills from resume
    resume_skills, resume_description = extract_skills_from_text(resume_text)
    resume_skills_lower = [s.lower() for s in resume_skills]
    
    # Initialize similarity columns
    jobs_df = jobs_df.copy()
    jobs_df['Skill Similarity Percentage'] = 0.0
    jobs_df['Description Similarity Percentage'] = 0.0
    
    # Check available columns
    has_skills_column = 'Skills' in jobs_df.columns or 'skills' in jobs_df.columns
    skills_col = 'Skills' if 'Skills' in jobs_df.columns else 'skills'
    
    # Ensure Description column exists
    desc_col = 'Description' if 'Description' in jobs_df.columns else 'job_description'
    if desc_col not in jobs_df.columns:
        raise ValueError("No 'Description' or 'job_description' column found in the data")
    
    # Skill-based similarity (if available)
    if has_skills_column:
        jobs_df['Skill Similarity Score'] = jobs_df.apply(
            lambda row: calculate_skill_similarity(
                resume_skills_lower,
                str(row.get(skills_col, '')),
                str(row.get('Title', row.get('title', '')))
            ),
            axis=1
        )
        jobs_df['Skill Similarity Percentage'] = (jobs_df['Skill Similarity Score'] * 100).round(2)
    
    # Calculate Description Similarity Score
    job_descriptions = jobs_df[desc_col].fillna('').astype(str).tolist()
    jobs_df['Description Similarity Score'] = calculate_description_similarity(
        resume_description,
        job_descriptions
    )
    jobs_df['Description Similarity Percentage'] = (jobs_df['Description Similarity Score'] * 100).round(2)
    
    # Final Combined Score
    if has_skills_column:
        jobs_df['Final Score'] = (
            (jobs_df['Skill Similarity Percentage'] * skill_weight) + 
            (jobs_df['Description Similarity Percentage'] * description_weight)
        ).round(2)
    else:
        # If no skills, use 100% description similarity for the final score
        jobs_df['Final Score'] = jobs_df['Description Similarity Percentage']
    
    # Sort by final score
    jobs_df = jobs_df.sort_values(by='Final Score', ascending=False)
    
    return jobs_df


def match_jobs_from_yaml(
    resume_yaml_content: str,
    jobs_df: pd.DataFrame,
    skill_weight: float = 0.7,
    description_weight: float = 0.3
) -> pd.DataFrame:
    """
    Match jobs with a resume from YAML content.
    
    Args:
        resume_yaml_content: YAML string containing resume data
        jobs_df: DataFrame with job listings
        skill_weight: Weight for skill similarity
        description_weight: Weight for description similarity
        
    Returns:
        DataFrame with added similarity columns, sorted by final score
    """
    import yaml
    
    # Parse YAML
    try:
        cleaned = resume_yaml_content.replace("```yaml", "").replace("```", "").strip()
        resume_data = yaml.safe_load(cleaned) or {}
    except Exception as e:
        raise ValueError(f"Failed to parse YAML: {e}")
    
    # Build text blob from resume fields
    resume_skills = []
    resume_summary_parts = []
    
    if isinstance(resume_data, dict):
        if "skills" in resume_data and isinstance(resume_data["skills"], (list, tuple)):
            resume_skills = [str(s) for s in resume_data["skills"]]
        if "summary" in resume_data:
            resume_summary_parts.append(str(resume_data["summary"]))
        if "experience" in resume_data and isinstance(resume_data["experience"], (list, tuple)):
            for exp in resume_data["experience"]:
                resume_summary_parts.append(str(exp))
        if "projects" in resume_data and isinstance(resume_data["projects"], (list, tuple)):
            for prj in resume_data["projects"]:
                resume_summary_parts.append(str(prj))
    
    resume_text = " ".join(resume_summary_parts + [" ".join(resume_skills)])
    
    return match_jobs_with_resume(resume_text, jobs_df, skill_weight, description_weight)

