Task 2 – Error Handling and Timeouts

Project: AI Resume Analyzer API

Overview

This task improves the AI Resume Analyzer API with error handling, timeout management, retry support, request logging, token limits, and batch resume processing.

Technologies Used

- Python 3.12
- FastAPI
- Google Gemini API
- Uvicorn
- Python-dotenv
- Asyncio
- Logging

Features Implemented

1. LLM Error Handling
   
   - Handles timeout errors.
   - Handles rate-limit errors.
   - Handles invalid JSON responses.
   - Provides user-friendly error messages.

2. Timeout and Retry
   
   - Configured a timeout for the Gemini API call.
   - Implements retry handling in the resume analyzer.

3. Resume Token Limit
   
   - Maximum estimated resume length: 10,000 tokens.
   - Returns HTTP 413 when the limit is exceeded.
   - Uses approximate token estimation based on text length.

4. Request Logging
   
   - Uses Python logging.
   - Generates a unique request ID for each API request.
   - Includes the request ID in the response header.

5. Batch Resume Analysis
   
   - Added the POST "/analyze-batch" endpoint.
   - Supports multiple resumes in one request.
   - Uses asyncio concurrency control.
   - Maximum concurrent analyses: 3.

API Endpoints

Method| Endpoint| Description
GET| "/health"| Checks API health
POST| "/analyze"| Analyzes a single resume
POST| "/analyze-batch"| Analyzes multiple resumes

Failure Testing Results

Failure Case| Status Code| Result
Resume exceeds token limit| 413| Passed
Unsupported PDF upload| 415| Passed
Missing resume| 400| Passed
Invalid JSON response (simulated)| 502| Passed
LLM timeout (simulated)| 503| Passed
Rate limit error (simulated)| 503| Passed

Batch Testing

- Tested with two sample resumes.
- API returned HTTP 200.
- Both resumes were processed.
- Maximum concurrency configured to 3.

Run the Application

pip install -r requirements.txt
python -m uvicorn main:app --reload

Open Swagger documentation:

http://127.0.0.1:8000/docs

Conclusion

Successfully implemented error handling, request tracking, token validation, and batch resume analysis in the AI Resume Analyzer API.