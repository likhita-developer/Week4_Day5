# Week 4 Day 5 - Project Demo Guide

## Project: AI Resume Analyzer API

### 1. Introduction (30 seconds)
This project is an AI-powered Resume Analyzer built using Python, FastAPI and Google Gemini API.

### 2. Analyzer API (1 minute)
- Start the FastAPI application.
- Open Swagger UI at http://127.0.0.1:8000/docs.
- Demonstrate the resume analysis endpoint.
- Explain the extracted skills, job matching score and analysis.

### 3. Error Handling (1 minute)
Demonstrate:
- Invalid file type handling.
- Empty resume validation.
- Timeout and retry handling.
- Token limit protection.
- Batch resume analysis.

### 4. Tests and Evaluation (1 minute)
- Run pytest.
- Show the four passing API tests.
- Explain the golden dataset containing eight resumes.
- Compare Prompt V1 accuracy (87.5%) and Prompt V2 accuracy (100%).
- Explain precision and recall results.

### 5. Conclusion (30 seconds)
The project demonstrates API development, LLM integration, validation, error handling, automated testing and evaluation.

## Technologies
- Python 3.12
- FastAPI
- Google Gemini API
- Pytest
- Uvicorn
