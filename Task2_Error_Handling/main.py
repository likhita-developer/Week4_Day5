import asyncio
import logging
import math
import uuid

from fastapi import (
    FastAPI,
    Form,
    File,
    UploadFile,
    HTTPException,
    Request
)

from resume_analyzer import (
    analyze_resume,
    LLMTimeoutError,
    LLMRateLimitError,
    LLMInvalidJSONError,
    LLMServiceError
)


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="AI Resume Analyzer API - Task 2",
    description="Resume analysis API with error handling and batch processing",
    version="2.0"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 2 * 1024 * 1024
MAX_RESUME_TOKENS = 10000

# Batch processing configuration
MAX_CONCURRENT_ANALYSES = 3
batch_semaphore = asyncio.Semaphore(MAX_CONCURRENT_ANALYSES)


# --------------------------------------------------
# REQUEST ID MIDDLEWARE
# --------------------------------------------------

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    logger.info(
        "Request received. Request ID: %s",
        request_id
    )

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id

    return response


# --------------------------------------------------
# TOKEN ESTIMATION
# --------------------------------------------------

def estimate_tokens(text: str) -> int:
    """
    Rough token estimation.
    Approximately 1 token per 4 characters.
    """

    return math.ceil(len(text) / 4)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI Resume Analyzer API is running"
    }


# --------------------------------------------------
# ANALYZE SINGLE RESUME
# --------------------------------------------------

@app.post("/analyze")
async def analyze(
    request: Request,
    job_description: str = Form(...),
    resume_text: str = Form(None),
    file: UploadFile = File(None)
):

    request_id = request.state.request_id

    logger.info(
        "Analysis request received. Request ID: %s",
        request_id
    )

    # Validate job description
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # Read uploaded file if provided
    if file is not None and file.filename:

        if not file.filename.lower().endswith(".txt"):
            raise HTTPException(
                status_code=415,
                detail="Only TXT files are supported."
            )

        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file exceeds the 2 MB limit."
            )

        try:
            resume_text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Resume file must use UTF-8 encoding."
            )

    # Validate resume
    if resume_text is None:
        raise HTTPException(
            status_code=400,
            detail="Please provide resume text or upload a TXT file."
        )

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume cannot be empty."
        )

    # Check token limit
    token_count = estimate_tokens(resume_text)

    if token_count > MAX_RESUME_TOKENS:
        raise HTTPException(
            status_code=413,
            detail="Resume exceeds the maximum limit of 10000 estimated tokens."
        )

    # Call Gemini analyzer
    try:

        result = await asyncio.to_thread(
            analyze_resume,
            resume_text,
            job_description
        )

        logger.info(
            "Analysis completed successfully. Request ID: %s",
            request_id
        )

        return {
            "status": "success",
            "request_id": request_id,
            "estimated_resume_tokens": token_count,
            "result": result
        }

    except LLMTimeoutError:

        logger.error(
            "LLM timeout. Request ID: %s",
            request_id
        )

        raise HTTPException(
            status_code=503,
            detail={
                "error": "AI service timeout",
                "message": "The AI service took too long. Please try again.",
                "request_id": request_id
            }
        )

    except LLMRateLimitError:

        logger.error(
            "LLM rate limit reached. Request ID: %s",
            request_id
        )

        raise HTTPException(
            status_code=503,
            detail={
                "error": "Rate limit exceeded",
                "message": "The AI service is busy. Please try again later.",
                "request_id": request_id
            }
        )

    except LLMInvalidJSONError:

        logger.error(
            "Invalid JSON from LLM. Request ID: %s",
            request_id
        )

        raise HTTPException(
            status_code=502,
            detail={
                "error": "Invalid AI response",
                "message": "The AI returned an invalid response. Please try again.",
                "request_id": request_id
            }
        )

    except LLMServiceError:

        logger.exception(
            "LLM service error. Request ID: %s",
            request_id
        )

        raise HTTPException(
            status_code=503,
            detail={
                "error": "AI service unavailable",
                "message": "The AI service is temporarily unavailable.",
                "request_id": request_id
            }
        )

    except Exception:

        logger.exception(
            "Unexpected analysis error. Request ID: %s",
            request_id
        )

        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal server error",
                "message": "An unexpected error occurred.",
                "request_id": request_id
            }
        )


# --------------------------------------------------
# BATCH RESUME ANALYSIS
# --------------------------------------------------

@app.post("/analyze-batch")
async def analyze_batch(
    job_description: str = Form(...),
    resumes: list[str] = Form(...)
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required."
        )

    if not resumes:
        raise HTTPException(
            status_code=400,
            detail="At least one resume is required."
        )

    logger.info(
        "Batch analysis started. Total resumes: %s",
        len(resumes)
    )

    async def analyze_one(resume_text, index):

        if not resume_text.strip():
            return {
                "resume_number": index,
                "status": "error",
                "status_code": 400,
                "message": "Resume cannot be empty."
            }

        token_count = estimate_tokens(resume_text)

        if token_count > MAX_RESUME_TOKENS:
            return {
                "resume_number": index,
                "status": "error",
                "status_code": 413,
                "message": "Resume exceeds the token limit."
            }

        # Limit simultaneous Gemini requests
        async with batch_semaphore:

            try:
                result = await asyncio.to_thread(
                    analyze_resume,
                    resume_text,
                    job_description
                )

                return {
                    "resume_number": index,
                    "status": "success",
                    "status_code": 200,
                    "estimated_tokens": token_count,
                    "result": result
                }

            except LLMTimeoutError:
                return {
                    "resume_number": index,
                    "status": "error",
                    "status_code": 503,
                    "message": "AI service timeout. Please try again."
                }

            except LLMRateLimitError:
                return {
                    "resume_number": index,
                    "status": "error",
                    "status_code": 503,
                    "message": "AI service is busy. Please try again later."
                }

            except LLMInvalidJSONError:
                return {
                    "resume_number": index,
                    "status": "error",
                    "status_code": 502,
                    "message": "AI returned an invalid response."
                }

            except LLMServiceError:
                return {
                    "resume_number": index,
                    "status": "error",
                    "status_code": 503,
                    "message": "AI service is temporarily unavailable."
                }

            except Exception:
                logger.exception(
                    "Batch analysis failed for resume %s",
                    index
                )

                return {
                    "resume_number": index,
                    "status": "error",
                    "status_code": 500,
                    "message": "Unexpected error during analysis."
                }

    results = await asyncio.gather(
        *[
            analyze_one(resume, index)
            for index, resume in enumerate(resumes, start=1)
        ]
    )

    successful = sum(
        item["status"] == "success"
        for item in results
    )

    failed = len(results) - successful

    logger.info(
        "Batch analysis completed. Successful: %s, Failed: %s",
        successful,
        failed
    )

    return {
        "status": "completed",
        "total_resumes": len(resumes),
        "successful": successful,
        "failed": failed,
        "maximum_concurrent_analyses": MAX_CONCURRENT_ANALYSES,
        "results": results
    }