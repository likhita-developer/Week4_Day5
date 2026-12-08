import json
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
import main
import resume_analyzer

client = TestClient(main.app)

MOCK_RESULT = {
    "candidate_name": "Rahul Sharma",
    "score": 85,
    "matched_skills": ["Python", "FastAPI"],
    "missing_skills": ["Docker"],
    "reasoning": "Good Python and FastAPI experience.",
    "token_usage": {
        "input_tokens": 100,
        "output_tokens": 50,
        "total_tokens": 150
    },
    "estimated_cost_usd": 0.0001
}


def test_successful_analysis():
    with patch("main.analyze_resume", return_value=MOCK_RESULT):
        response = client.post(
            "/analyze",
            data={
                "job_description": "Python Developer",
                "resume_text": "Rahul has Python and FastAPI experience."
            }
        )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["result"]["candidate_name"] == "Rahul Sharma"
    assert response.json()["result"]["score"] == 85


def test_empty_resume_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "file": ("empty.txt", b"", "text/plain")
        }
    )

    assert response.status_code == 400


def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "file": ("resume.pdf", b"sample pdf content", "application/pdf")
        }
    )

    assert response.status_code == 415


def test_invalid_json_then_success():
    invalid_response = SimpleNamespace(
        text="This is not valid JSON",
        usage_metadata=None
    )

    valid_response = SimpleNamespace(
        text=json.dumps({
            "candidate_name": "Rahul Sharma",
            "score": 85,
            "matched_skills": ["Python", "FastAPI"],
            "missing_skills": ["Docker"],
            "reasoning": "Good Python and FastAPI experience."
        }),
        usage_metadata=None
    )

    with patch(
        "resume_analyzer.client.models.generate_content",
        side_effect=[invalid_response, valid_response]
    ) as mock_generate:

        with patch("resume_analyzer.time.sleep"):
            result = resume_analyzer.analyze_resume(
                "Rahul has Python and FastAPI experience.",
                "Python Developer"
            )

    assert result["candidate_name"] == "Rahul Sharma"
    assert result["score"] == 85
    assert mock_generate.call_count == 2