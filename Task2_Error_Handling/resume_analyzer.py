import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

MODEL_NAME = "gemini-3.5-flash-lite"

# LLM timeout: 15 seconds
client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(timeout=15000)
)

INPUT_COST_PER_MILLION = float(
    os.getenv("INPUT_COST_PER_MILLION", "0")
)

OUTPUT_COST_PER_MILLION = float(
    os.getenv("OUTPUT_COST_PER_MILLION", "0")
)


# Custom errors
class LLMTimeoutError(Exception):
    pass


class LLMRateLimitError(Exception):
    pass


class LLMInvalidJSONError(Exception):
    pass


class LLMServiceError(Exception):
    pass


def analyze_resume(resume_text, job_description):

    prompt = f"""
You are an expert AI Resume Analyzer.

Analyze the candidate's resume against the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Return ONLY valid JSON in this format:

{{
    "candidate_name": "Candidate Name",
    "score": 78,
    "matched_skills": ["Python", "SQL"],
    "missing_skills": ["Docker", "AWS"],
    "reasoning": "Explanation of the matching score."
}}

Rules:
1. Score must be between 0 and 100.
2. Identify skills based on resume evidence.
3. Do not invent candidate details or skills.
4. Give a fair score.
5. If the name is unavailable, return "Not specified".
"""

    max_attempts = 3
    last_error = None

    for attempt in range(1, max_attempts + 1):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            if not response.text:
                raise json.JSONDecodeError(
                    "Empty Gemini response", "", 0
                )

            # Parse JSON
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

            score = result["score"]

            if (
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not 0 <= score <= 100
            ):
                raise ValueError("Invalid resume score")

            if not isinstance(result["matched_skills"], list):
                raise ValueError("Invalid matched_skills")

            if not isinstance(result["missing_skills"], list):
                raise ValueError("Invalid missing_skills")

            if not isinstance(result["reasoning"], str):
                raise ValueError("Invalid reasoning")

            # Token usage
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

            # Estimated API cost
            estimated_cost = (
                input_tokens * INPUT_COST_PER_MILLION
                + output_tokens * OUTPUT_COST_PER_MILLION
            ) / 1_000_000

            result["token_usage"] = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            }

            result["estimated_cost_usd"] = round(
                estimated_cost, 8
            )

            return result

        except json.JSONDecodeError as exc:
            last_error = exc

            if attempt == max_attempts:
                raise LLMInvalidJSONError(
                    "The AI returned invalid JSON. Please try again."
                ) from exc

            time.sleep(1)

        except ValueError:
            # Schema or field validation errors
            raise

        except Exception as exc:

            last_error = exc

            error_name = type(exc).__name__.lower()
            error_message = str(exc).lower()
            status_code = getattr(exc, "status_code", None)

            # Timeout
            if (
                isinstance(exc, TimeoutError)
                or "timeout" in error_name
                or "timed out" in error_message
            ):
                if attempt == max_attempts:
                    raise LLMTimeoutError(
                        "AI service timed out. Please try again."
                    ) from exc

            # Rate limit
            elif status_code == 429 or any(
                word in error_name
                for word in ["ratelimit", "toomanyrequests"]
            ):
                if attempt == max_attempts:
                    raise LLMRateLimitError(
                        "AI service is busy. Please try again later."
                    ) from exc

            # Other server errors
            elif status_code and status_code >= 500:
                if attempt == max_attempts:
                    raise LLMServiceError(
                        "AI service is temporarily unavailable."
                    ) from exc

            else:
                raise LLMServiceError(
                    "Resume analysis failed. Please try again."
                ) from exc

            # Wait before retry
            time.sleep(attempt)

    raise LLMServiceError(
        "Resume analysis failed after multiple attempts."
    ) from last_error