# ML Model Integration Guide

This guide explains how the ML-based job matching system has been integrated with the scraper and website.

## Overview

The ML model from `MatchMyResume-ML-main/tf_model.ipynb` has been integrated into the Flask API and Next.js website to provide AI-powered job matching based on resume similarity.

## Architecture

1. **ML Matcher Module** (`api/ml_matcher.py`): 
   - Extracts skills from resumes (PDF or text)
   - Calculates skill-based similarity
   - Calculates description-based semantic similarity using sentence transformers
   - Combines scores to rank jobs

2. **Flask API Endpoint** (`api/main.py`):
   - New `/api/match-jobs` endpoint
   - Accepts resume YAML or text
   - Returns ranked job matches with similarity scores

3. **Website Dashboard** (`matchmyresume-website-main/app/dashboard/page.tsx`):
   - Updated "Job Listings" tab to show matched jobs
   - Displays match scores, skill similarity, and description similarity
   - Auto-fetches matches on page load

## Installation

1. Install Python dependencies:
```bash
cd matchmyresume-scraper-main
pip install -r requirements.txt
```

2. The ML model will be automatically downloaded on first use (sentence-transformers model: `all-MiniLM-L6-v2`)

## Usage

### API Endpoint

**POST** `/api/match-jobs`

**Request Body:**
```json
{
  "resume_yaml": "yaml content here",  // Optional
  "resume_text": "text content here",  // Optional (use one of these)
  "top_k": 20,                         // Optional, default 20
  "skill_weight": 0.7,                 // Optional, default 0.7
  "description_weight": 0.3            // Optional, default 0.3
}
```

**Response:**
```json
{
  "matched_jobs": [
    {
      "title": "Software Engineer",
      "company": "Tech Corp",
      "location": "Remote",
      "link": "https://...",
      "description": "...",
      "skills": "...",
      "skill_similarity_percentage": 85.5,
      "description_similarity_percentage": 72.3,
      "final_score": 81.2
    }
  ],
  "total_jobs": 100,
  "top_k": 20
}
```

### Website Usage

1. Start the Flask API:
```bash
cd matchmyresume-scraper-main/api
python main.py
```

2. Start the Next.js website:
```bash
cd matchmyresume-website-main
npm run dev
```

3. Navigate to the Dashboard and click on the "Job Listings" tab
4. The system will automatically match jobs with your latest resume
5. Click "Match Jobs" to refresh the matches

## How It Works

1. **Skill Extraction**: The system extracts skills from your resume using a predefined skills list
2. **Skill Matching**: Compares extracted skills with job requirements (70% weight)
3. **Description Matching**: Uses sentence transformers to calculate semantic similarity between resume and job descriptions (30% weight)
4. **Final Score**: Combines both scores to rank jobs
5. **Critical Skills**: Some roles require critical skills (e.g., Python for Python Developer) - jobs without these get 0% match

## Features

- **Automatic Matching**: Matches jobs automatically when you visit the dashboard
- **Score Visualization**: Color-coded scores (green ≥70%, yellow ≥50%, red <50%)
- **Multiple Metrics**: Shows skill match, description match, and final score
- **Ranked Results**: Jobs sorted by relevance
- **Direct Links**: Click to view job postings

## Troubleshooting

1. **"ML matcher module not available"**: 
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check that `ml_matcher.py` is in the `api/` directory

2. **"No job data found"**:
   - Ensure CSV files exist in the scraper directory
   - Check that jobs have been scraped

3. **"No resume found"**:
   - Generate a resume first using the resume generator
   - Check that `generated_resumes.log` exists and contains data

4. **Slow matching**:
   - First run downloads the ML model (~80MB)
   - Subsequent runs are faster
   - Consider reducing `top_k` for faster results

## Model Details

- **Model**: `all-MiniLM-L6-v2` (Sentence Transformers)
- **Embedding Dimension**: 384
- **Use Case**: Semantic text similarity
- **License**: Apache 2.0

## Future Enhancements

- Add filtering by score threshold
- Add job category filtering
- Cache embeddings for faster matching
- Add batch processing for multiple resumes
- Support for custom skill lists

