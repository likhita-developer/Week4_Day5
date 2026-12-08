from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from resume_analyzer import analyze_resume
import logging

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Analyze resumes against job descriptions using Gemini AI",
    version="1.0.0"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# File validation settings
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB

ALLOWED_EXTENSIONS = {".txt"}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "AI Resume Analyzer API is running"
    }


@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume_text: str = Form(None),
    file: UploadFile = File(None)
):

    # Validate job description
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    # Accept either uploaded file or resume text
    if file is None and not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Please provide a resume file or resume text"
        )

    if file is not None:

        filename = file.filename or ""
        extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        # Validate file type
        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail="Only TXT resume files are supported"
            )

        # Read uploaded file
        content = await file.read(MAX_FILE_SIZE + 1)

        # Validate file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file exceeds the 2 MB size limit"
            )

        try:
            resume_content = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Resume file must use UTF-8 encoding"
            )

    else:
        resume_content = resume_text

    if not resume_content.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume content cannot be empty"
        )

    try:
        result = analyze_resume(
            resume_content,
            job_description
        )

        logger.info("Resume analysis completed successfully")

        return JSONResponse(
            status_code=200,
            content=result
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Resume analysis failed")
        raise HTTPException(
            status_code=502,
            detail="Resume analysis failed. Please try again."
        )