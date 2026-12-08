AI Resume Analyzer API

Project Overview

An AI-powered Resume Analyzer built using FastAPI and Google Gemini API. It accepts resume text or TXT file uploads and compares candidate skills against a given job description.

Technologies Used

- Python 3.12
- FastAPI
- Google Gemini API
- Uvicorn
- Python Multipart
- Python Dotenv

Project Structure

Task1_Analyzer_API/
├── main.py
├── resume_analyzer.py
├── requirements.txt
├── .env.example
├── .gitignore
├── sample_resume.txt
├── sample_resume.pdf
└── README.md

Installation

Install dependencies:

pip install -r requirements.txt

Create a ".env" file and add your Gemini API key:

GEMINI_API_KEY=your_api_key_here

Run the Application

python -m uvicorn main:app --reload

API Endpoints

1. Health Check

- Method: GET
- Endpoint: "/health"
- Checks whether the API is running.

2. Resume Analysis

- Method: POST
- Endpoint: "/analyze"
- Accepts a job description and either resume text or a TXT file.
- Returns candidate name, matching score, matched skills, missing skills, reasoning, token usage, and estimated cost.

API Documentation

Open Swagger UI:

"http://127.0.0.1:8000/docs"

Validation and Testing Results

HTTP Status| Description| Result
200| Successful resume analysis| Passed
413| File exceeds 2 MB limit| Passed
415| Unsupported file type| Passed
422| Missing required input| Passed

File Size Limit

Maximum uploaded resume file size: 2 MB.

Security

- API key is stored in ".env".
- ".env" is excluded using ".gitignore".
- ".env.example" contains only a placeholder.

Conclusion

Successfully developed and tested an AI Resume Analyzer API using FastAPI and Google Gemini. The application supports resume analysis, file validation, and structured JSON responses.