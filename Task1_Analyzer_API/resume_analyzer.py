import os
import json
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

# Use the model that you successfully tested
MODEL_NAME = "gemini-3.5-flash-lite"

# Estimated pricing per 1 million tokens (USD).
# Configure actual rates using your model's current pricing.
INPUT_COST_PER_MILLION = float(
    os.getenv("INPUT_COST_PER_MILLION", "0")
)

OUTPUT_COST_PER_MILLION = float(
    os.getenv("OUTPUT_COST_PER_MILLION", "0")
)


def analyze_resume(resume_text, job_description):

    prompt = f"""
You are an expert AI Resume Analyzer.

Analyze the candidate's resume against the given job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Return ONLY valid JSON in this exact format:

{{
    "candidate_name": "Candidate Name",
    "score": 78,
    "matched_skills": ["Python", "SQL"],
    "missing_skills": ["Docker", "AWS"],
    "reasoning": "Explanation of the matching score."
}}

Rules:
1. Score must be between 0 and 100.
2. Identify skills based on evidence in the resume.
3. Do not invent candidate details or skills.
4. Give a fair score based on relevant skills and experience.
5. If candidate name is unavailable, return "Not specified".
"""

    # Generate response using Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    # Parse JSON response
    if not response.text:
        raise ValueError("Gemini returned an empty response")

    result = json.loads(response.text)

    # Validate required fields
    required_fields = [
        "candidate_name",
        "score",
        "matched_skills",
        "missing_skills",
        "reasoning"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing field: {field}")

    # Validate score
    score = result["score"]

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Score must be numeric")

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")

    # Validate skills
    if not isinstance(result["matched_skills"], list):
        raise ValueError("matched_skills must be a list")

    if not isinstance(result["missing_skills"], list):
        raise ValueError("missing_skills must be a list")

    # Validate reasoning
    if not isinstance(result["reasoning"], str):
        raise ValueError("reasoning must be text")

    # Get token usage safely
    usage = response.usage_metadata

    if usage:
        input_tokens = usage.prompt_token_count or 0
        output_tokens = usage.candidates_token_count or 0
        total_tokens = usage.total_token_count or (
            input_tokens + output_tokens
        )
    else:
        input_tokens = 0
        output_tokens = 0
        total_tokens = 0

    # Calculate estimated API cost in USD
    estimated_cost = (
        input_tokens * INPUT_COST_PER_MILLION
        + output_tokens * OUTPUT_COST_PER_MILLION
    ) / 1_000_000

    # Add token usage to response
    result["token_usage"] = {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens
    }

    # Add estimated cost to response
    result["estimated_cost_usd"] = round(
        estimated_cost, 8
    )

    return result