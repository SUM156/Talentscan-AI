"""
config.py
=========
ONE central place for every setting the app needs: file paths, database
location, upload limits, and (optional) email server details.

Settings can be overridden using a `.env` file (see .env.example) without
ever touching this code -- that's what `os.getenv("NAME", default)` does:
"use the environment variable if it's set, otherwise fall back to default".
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent      # project root folder
DATA_DIR = BASE_DIR / "data"                            # skills.json, resumes.db live here
EXPORTS_DIR = BASE_DIR / "exports"                       # exported CSV/JSON files go here
LOGS_DIR = BASE_DIR / "logs"                              # app.log lives here

# Create these folders automatically the first time the app starts
for d in (DATA_DIR, EXPORTS_DIR, LOGS_DIR):
    d.mkdir(parents=True, exist_ok=True)

SKILLS_FILE = DATA_DIR / "skills.json"

# ---------------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'resumes.db'}")

# ---------------------------------------------------------------------------
# FILE UPLOAD LIMITS
# ---------------------------------------------------------------------------
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

# ---------------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------------
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ---------------------------------------------------------------------------
# EMAIL (OPTIONAL — leave blank if you don't need email reports)
# ---------------------------------------------------------------------------
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@talentscan.ai")
