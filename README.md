Week 4 Day 5 – AI Resume Analyzer API

Project Overview

The AI Resume Analyzer is an AI-powered application developed using Python, FastAPI, and Google Gemini.

It analyzes uploaded resumes against job descriptions, extracts candidate skills, calculates job-matching scores, and provides reasoning for the results.

The project is developed in four tasks covering API development, error handling, testing, evaluation, and documentation.

Technologies Used

- Python 3.12
- FastAPI
- Google Gemini API
- Google GenAI SDK
- Uvicorn
- Python-dotenv
- Pytest
- HTTPX
- Asyncio
- Logging
- JSON

Project Structure

Week4_Day5/
│
├── Task1_Analyzer_API/
│   ├── main.py
│   ├── resume_analyzer.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── .gitignore
│   └── sample_resume.txt
│
├── Task2_Error_Handling/
│   ├── main.py
│   ├── resume_analyzer.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── .gitignore
│   ├── README.md
│   ├── sample_resume.pdf
│   ├── sample_resume.txt
│   ├── test_invalid_json.py
│   ├── test_rate_limit.py
│   ├── test_timeout.py
│   └── token_limit_resume.txt
│
├── Task1_Tests_Evaluation/
│   ├── main.py
│   ├── resume_analyzer.py
│   ├── test_api.py
│   ├── golden_dataset/
│   ├── golden_dataset.json
│   ├── evaluate.py
│   ├── evaluation_results.json
│   ├── score_consistency.py
│   ├── score_consistency_results.json
│   └── evaluation_report.md
│
└── README.md

Part 1 – Task 1: AI Resume Analyzer API

Purpose

Developed a REST API using FastAPI to analyze resumes against job descriptions using Google Gemini.

Features

- Accepts resume input and job descriptions.
- Extracts structured resume information.
- Identifies matched and missing skills.
- Calculates a job-matching score.
- Provides reasoning for the matching result.
- Tracks token usage.
- Estimates API cost.
- Validates uploaded files and input data.
- Protects API credentials using environment variables.

API Endpoints

Method| Endpoint| Description
GET| "/health"| Checks API health
POST| "/analyze"| Analyzes a resume
GET| "/docs"| Opens Swagger API documentation

Example Request

curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "accept: application/json" \
  -F "file=@sample_resume.pdf" \
  -F "job_description=Python Developer with Python, FastAPI, SQL and REST API skills"

Expected Analysis Information

The API produces structured information such as:

- Candidate name
- Matching score
- Matched skills
- Missing skills
- Reasoning
- Token usage
- Estimated API cost

Part 1 – Task 2: Error Handling and Timeouts

Purpose

Improve API reliability by handling LLM failures, timeouts, large resumes, and multiple resume requests.

Features

LLM Error Handling

- Handles timeout errors.
- Handles rate-limit errors.
- Handles invalid JSON responses.
- Returns user-friendly error messages.

Timeout and Retry

- Configures a timeout for Gemini API calls.
- Implements retry handling for temporary failures.

Resume Token Limit

- Maximum estimated resume length: 10,000 tokens.
- Uses approximate token estimation.
- Returns HTTP 413 when the limit is exceeded.

Request Logging

- Uses Python logging.
- Generates a unique request ID.
- Includes the request ID in the response header.

Batch Resume Analysis

- Provides a "POST /analyze-batch" endpoint.
- Supports multiple resumes.
- Uses asyncio concurrency control.
- Maximum configured concurrency: 3.

Failure Testing

Failure Scenario| HTTP Status| Result
Resume exceeds token limit| 413| Passed
Unsupported file type| 415| Passed
Missing resume| 400| Passed
Invalid JSON response| 502| Passed
LLM timeout| 503| Passed
Rate-limit error| 503| Passed

Batch Testing

- Tested using two sample resumes.
- Both resumes were processed successfully.
- API returned HTTP 200.
- Maximum concurrency configured to 3.

Part 2 – Task 1: Tests and Evaluation

Purpose

Evaluate the reliability and accuracy of the AI Resume Analyzer using automated tests, a golden dataset, and score consistency experiments.

Automated Testing

Used Pytest, FastAPI TestClient, and mocked LLM responses.

Test scenarios:

1. Successful resume analysis.
2. Empty file validation.
3. Unsupported file type validation.
4. Invalid JSON response followed by a successful retry.

Test Results: 4 tests passed.

Golden Dataset

Created a dataset of eight synthetic resumes with expected technical skills.

The dataset includes different technical backgrounds, including:

- Python development
- Machine learning
- Java development
- Web development
- Data analytics
- Cloud technologies
- Computer science
- Natural language processing

Skill Extraction Evaluation

Compared two prompts using precision, recall, and exact-match accuracy.

Metric| Prompt V1| Prompt V2
Successful resumes| 8/8| 8/8
Precision| 100%| 100%
Recall| 100%| 100%
Exact-match accuracy| 87.5%| 100%

Prompt V2 improved exact-match accuracy by 12.5 percentage points.

Score Consistency

Each of the eight resumes was evaluated twice against the same job description.

Results:

- 8 resumes evaluated.
- 16 successful analysis runs.
- 7 resumes received identical scores.
- One resume had a score difference of 5 points.
- Average absolute score difference: 0.625 points.

Test Coverage

Module| Coverage
main.py| 48%
resume_analyzer.py| 63%
Overall| 54%

The overall test coverage was improved from 41% to 54%.

Evaluation Report

Detailed results are available in:

- "evaluation_report.md"
- "evaluation_results.json"
- "score_consistency_results.json"

Part 2 – Task 2: README and Demo

Purpose

Document the complete AI Resume Analyzer project and demonstrate its functionality, output, and limitations.

Five-Minute Demo Plan

Minute 1 – Project Introduction

- Explain the purpose of the AI Resume Analyzer.
- Introduce the technologies used.

Minute 2 – Resume Upload

- Open Swagger documentation.
- Upload a sample resume.
- Provide a job description.

Minute 3 – Structured Output

- Show the extracted candidate information.
- Explain matched and missing skills.
- Show the matching score and reasoning.

Minute 4 – Failure Case

- Demonstrate an invalid file or another validation failure.
- Explain the HTTP error response and error handling.

Minute 5 – Testing and Conclusion

- Show automated test results.
- Explain evaluation accuracy.
- Discuss limitations and fairness.

Questions and Answers

Q1. Can the AI Resume Analyzer be wrong?

Yes. AI-generated results may contain incorrect or incomplete information. The model may miss skills, misunderstand resume content, or produce an inaccurate matching score. Therefore, human verification is important before making hiring decisions.

Q2. How do you stop bias?

Bias can be reduced by:

- Evaluating candidates using job-related skills.
- Avoiding sensitive personal characteristics.
- Applying consistent evaluation criteria.
- Reviewing AI-generated scores manually.
- Ensuring human involvement in hiring decisions.

Setup Instructions

1. Clone the Repository

git clone <YOUR_GITHUB_REPOSITORY_URL>

2. Navigate to the Required Task Folder

For example:

cd Week4_Day5/Task1_Analyzer_API

3. Create a Virtual Environment

python -m venv venv

Activate it in Windows PowerShell:

.\venv\Scripts\Activate.ps1

4. Install Dependencies

pip install -r requirements.txt

5. Configure Environment Variables

Create a ".env" file using ".env.example" as a reference.

Example:

GEMINI_API_KEY=your_gemini_api_key_here

Never upload the actual ".env" file or API key to GitHub.

6. Run the Application

python -m uvicorn main:app --reload

Open Swagger documentation:

http://127.0.0.1:8000/docs

Repeat the setup using the relevant task folder when running the other API versions.

Limitations

- The application depends on Google Gemini API availability.
- AI-generated analysis may be incorrect or incomplete.
- Token estimation is approximate.
- Resume scoring depends on the job description and model interpretation.
- Scanned PDFs may require OCR support.
- API rate limits may affect request processing.
- The application does not guarantee hiring suitability or employment outcomes.

Fairness and Responsible AI

The AI Resume Analyzer is intended to support recruitment analysis, not replace human decision-making.

To promote fairness:

- Evaluate candidates based on job-related qualifications.
- Avoid sensitive personal characteristics in candidate evaluation.
- Use consistent job descriptions and evaluation criteria.
- Verify extracted skills and scores.
- Review AI-generated reasoning before making decisions.
- Keep a human involved in final recruitment decisions.

Conclusion

The Week 4 Day 5 project demonstrates the development and evaluation of an AI-powered Resume Analyzer API.

Across the four tasks, the project covers:

1. Building a FastAPI-based AI Resume Analyzer.
2. Implementing error handling, timeouts, retries, logging, and batch processing.
3. Testing the API and evaluating skill extraction and score consistency.
4. Documenting the project and preparing a practical demonstration.

This project demonstrates practical knowledge of FastAPI, Python, LLM integration, automated testing, evaluation, error handling, and responsible AI.

Course: Week 4 – Day 5
Project: AI Resume Analyzer API
Language: Python 3.12
LLM: Google Gemini API