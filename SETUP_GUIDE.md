# Complete Setup Guide - MatchMyResume

This guide will help you get the entire MatchMyResume system up and running.

## Prerequisites

- Python 3.8+ installed
- Node.js 18+ and npm installed
- Internet connection (for scraping and ML model download)

## Step 1: Setup Backend (Flask API)

1. **Navigate to the scraper directory:**
   ```bash
   cd matchmyresume-scraper-main
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note:** This will install:
   - Flask and Flask-CORS for the API
   - sentence-transformers for ML matching
   - pandas for data handling
   - beautifulsoup4 and requests for web scraping
   - And other required packages

3. **Start the Flask API server:**
   ```bash
   cd api
   python main.py
   ```
   
   You should see:
   ```
   * Running on http://127.0.0.1:5000
   ```

4. **Test the API:**
   - Open your browser and go to: `http://localhost:5000`
   - You should see a JSON response with available endpoints
   - Try: `http://localhost:5000/api/jobs` to see scraped jobs

## Step 2: Setup Frontend (Next.js Website)

1. **Open a NEW terminal window** (keep the Flask API running)

2. **Navigate to the website directory:**
   ```bash
   cd matchmyresume-website-main
   ```

3. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

4. **Start the development server:**
   ```bash
   npm run dev
   ```
   
   You should see:
   ```
   - Local:        http://localhost:3000
   ```

5. **Open your browser:**
   - Go to: `http://localhost:3000`
   - You should see the MatchMyResume landing page

## Step 3: Test the Scraper

1. **In the website:**
   - Click "Dashboard" in the top right
   - Go to the "Job Listings" tab
   - Click "Scrape New Jobs" button
   - Wait for it to scrape jobs from Internshala and Remotive
   - You should see a success message with the number of jobs scraped

2. **Verify scraping worked:**
   - Check that `matchmyresume-scraper-main/internships.csv` exists
   - Check that `matchmyresume-scraper-main/api/internships.csv` exists
   - Both should contain job listings

## Step 4: Test Job Matching

1. **First, generate a resume** (if you haven't already):
   - The system needs a resume in `api/generated_resumes.log`
   - If you don't have one, you'll need to use the resume generator

2. **Match jobs:**
   - In the Dashboard, go to "Job Listings" tab
   - Click "Match Jobs" button
   - The system will:
     - Load your latest resume
     - Match it against all scraped jobs
     - Display ranked results with similarity scores

3. **View results:**
   - Jobs are ranked by match score (0-100%)
   - Green scores (≥70%) = Excellent match
   - Yellow scores (≥50%) = Good match
   - Red scores (<50%) = Poor match
   - Click "View Job" to see the full job posting

## Troubleshooting

### API Not Starting
- **Error: "Port 5000 already in use"**
  - Another process is using port 5000
  - Solution: Kill the process or change the port in `main.py`

### Scraper Not Working
- **Error: "No jobs scraped"**
  - Check your internet connection
  - Some websites may block automated requests
  - Try again after a few minutes

### ML Matching Not Working
- **Error: "ML matcher module not available"**
  - Make sure all dependencies are installed: `pip install -r requirements.txt`
  - The sentence-transformers model will download automatically on first use (~80MB)

### Website Can't Connect to API
- **Error: "Failed to fetch"**
  - Make sure Flask API is running on port 5000
  - Check that `NEXT_PUBLIC_API_BASE_URL` is set correctly (defaults to `http://localhost:5000`)
  - Check browser console for CORS errors

### No Resume Found
- **Error: "No resume found"**
  - You need to generate a resume first
  - The resume should be in `api/generated_resumes.log`
  - Use the resume generator to create one

## API Endpoints

- `GET /` - Health check and API info
- `GET /api/logs` - Get generated resume logs
- `GET /api/jobs` - Get all scraped jobs
- `POST /api/match-jobs` - Match jobs with resume
- `POST /api/scrape-jobs` - Scrape new jobs
- `POST /api/enrich` - Generate interview questions

## Features

✅ **Job Scraping**
- Scrapes from Internshala and Remotive
- Saves to CSV files
- Can be triggered from the website

✅ **AI-Powered Job Matching**
- Uses sentence transformers for semantic matching
- Combines skill matching (70%) and description matching (30%)
- Ranks jobs by relevance

✅ **Beautiful Dashboard**
- View matched jobs with scores
- Color-coded match indicators
- Direct links to job postings

## Next Steps

1. **Generate a resume** using the resume generator
2. **Scrape jobs** using the "Scrape New Jobs" button
3. **Match jobs** with your resume
4. **Apply** to the best matches!

## Support

If you encounter any issues:
1. Check the console/terminal for error messages
2. Verify all dependencies are installed
3. Make sure both servers (Flask and Next.js) are running
4. Check that CSV files exist in the correct locations

Happy job hunting! 🚀

