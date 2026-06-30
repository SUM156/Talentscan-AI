"""
api.py
======
The REST API for TalentScan AI, built with FastAPI.
This lets OTHER programs (a mobile app, a JavaScript frontend, Postman, etc.)
use our resume parser without needing to open the Streamlit UI.

Run it with:  uvicorn src.api:app --reload
Then visit:   http://localhost:8000/docs   <- interactive Swagger documentation
"""

from io import BytesIO
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from pydantic import BaseModel

from src.parser import ResumeParser
from src.matcher import JobMatcher
from src.database import DatabaseService
from src.export import ExportService
from src.analytics import AnalyticsEngine
from src.webhooks import webhook_service
from src.email_report import email_service
from src.logger import logger
from src import config

app = FastAPI(
    title="TalentScan AI — Resume Parser API",
    version="1.0.0",
    description="Upload resumes, extract structured data, match against job descriptions, and view analytics.",
)

# One shared instance of each service for the whole app
parser = ResumeParser()
matcher = JobMatcher()
db = DatabaseService()
exporter = ExportService()
analytics = AnalyticsEngine(db)


# ---------------------------------------------------------------------------
# REQUEST BODY MODELS (Pydantic validates incoming JSON automatically)
# ---------------------------------------------------------------------------
class MatchRequest(BaseModel):
    resume_id: int
    job_description: str


class WebhookRequest(BaseModel):
    event: str
    url: str


class EmailReportRequest(BaseModel):
    resume_id: int
    to: List[str]


# ---------------------------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------------------------
@app.get("/health")
def health():
    """Simple endpoint to confirm the API is alive (useful for Docker/monitoring)."""
    return {"status": "healthy"}


# ---------------------------------------------------------------------------
# CORE RESUME ENDPOINTS
# ---------------------------------------------------------------------------
@app.post("/api/v1/parse")
async def parse_resume(file: UploadFile = File(...)):
    """Upload a resume file (.pdf / .docx / .txt) and get back structured data."""
    ext = "." + file.filename.rsplit(".", 1)[-1].lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {ext}")

    content = await file.read()
    if len(content) > config.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(400, "File too large")

    try:
        result = parser.parse_resume(BytesIO(content), file.filename)
    except Exception as e:
        logger.error(f"Parse failed: {e}")
        raise HTTPException(500, str(e))

    result.pop("raw_text", None)   # don't store/return the full raw text by default
    resume_id = db.save_resume(result)
    result["id"] = resume_id

    # Fire the "resume_parsed" webhook event (won't crash the request if it fails)
    webhook_service.trigger("resume_parsed", {"id": resume_id, "name": result["name"]})

    return result


@app.get("/api/v1/resumes")
def list_resumes(limit: int = Query(50, le=200), offset: int = 0):
    """List saved resumes (paginated)."""
    return db.get_resumes(limit=limit, offset=offset)


@app.get("/api/v1/resumes/{resume_id}")
def get_resume(resume_id: int):
    """Get one resume by its database ID."""
    resume = db.get_resume(resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    return resume


@app.delete("/api/v1/resumes/{resume_id}")
def delete_resume(resume_id: int):
    """Delete a resume by its database ID."""
    if not db.delete_resume(resume_id):
        raise HTTPException(404, "Resume not found")
    webhook_service.trigger("resume_deleted", {"id": resume_id})
    return {"deleted": True}


@app.get("/api/v1/search")
def search_resumes(q: str):
    """Search resumes by name, email, or skill keyword."""
    return db.search_resumes(q)


# ---------------------------------------------------------------------------
# JOB MATCHING
# ---------------------------------------------------------------------------
@app.post("/api/v1/match")
def match_resume(req: MatchRequest):
    """Compare a saved resume against a job description and get a match score."""
    resume = db.get_resume(req.resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    result = matcher.match(resume, req.job_description)
    webhook_service.trigger("match_found", {"resume_id": req.resume_id, "score": result["match_score"]})
    return result


# ---------------------------------------------------------------------------
# ANALYTICS
# ---------------------------------------------------------------------------
@app.get("/api/v1/analytics")
def get_analytics():
    """Overview dashboard data: top skills, top titles, timeline, etc."""
    return analytics.get_dashboard_metrics()


@app.get("/api/v1/analytics/similar/{resume_id}")
def get_similar(resume_id: int):
    """Find candidates with overlapping skills to a given resume."""
    return analytics.get_similar_candidates(resume_id)


@app.get("/api/v1/analytics/talent-pool")
def get_talent_pool():
    """Education-level breakdown of the whole candidate pool."""
    return analytics.get_talent_pool_summary()


# ---------------------------------------------------------------------------
# WEBHOOKS
# ---------------------------------------------------------------------------
@app.post("/api/v1/webhooks/register")
def register_webhook(req: WebhookRequest):
    """Register a URL to be called whenever an event (e.g. resume_parsed) happens."""
    ok = webhook_service.register(req.event, req.url)
    if not ok:
        raise HTTPException(400, f"Unknown event type: {req.event}")
    return {"registered": True}


# ---------------------------------------------------------------------------
# EMAIL REPORTS (requires SMTP_* values set in .env)
# ---------------------------------------------------------------------------
@app.post("/api/v1/email/resume-report")
def email_resume_report(req: EmailReportRequest):
    """Email a formatted summary of one resume to a list of addresses."""
    resume = db.get_resume(req.resume_id)
    if not resume:
        raise HTTPException(404, "Resume not found")
    sent = email_service.send_resume_report(req.to, resume)
    return {"sent": sent}
