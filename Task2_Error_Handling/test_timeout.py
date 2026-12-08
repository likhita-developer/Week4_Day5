from fastapi.testclient import TestClient
from unittest.mock import patch

from main import app
from resume_analyzer import LLMTimeoutError

client = TestClient(app)

def fake_analyzer(resume_text, job_description):
    raise LLMTimeoutError(
        "AI service timed out. Please try again."
    )

with patch("main.analyze_resume", side_effect=fake_analyzer):
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "Python developer with SQL experience"
        }
    )

    print("Status Code:", response.status_code)
    print("Response:", response.json())