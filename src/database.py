"""
database.py
===========
Handles ALL storage of parsed resumes using SQLite (a simple, file-based
database that needs ZERO setup -- no separate database server required).

Why SQLite instead of PostgreSQL/MySQL?
- It's a single file (data/resumes.db) -> super easy to run/test/deploy.
- Perfect for small/medium projects and demos.
- If you later need a "real" production database, you only need to change
  the connection logic in this one file -- nothing else in the project
  needs to know or care.
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

from src import config


class DatabaseService:
    def __init__(self, db_path: str = None):
        # Allows tests to pass a temporary db_path so they don't touch real data
        self.db_path = db_path or str(config.DATA_DIR / "resumes.db")
        self._init_db()

    def _connect(self):
        """Opens a new connection each time (SQLite connections are cheap)."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row   # lets us access columns by name, e.g. row["name"]
        return conn

    def _init_db(self):
        """Creates the 'resumes' table the first time the app runs."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS resumes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    phone TEXT,
                    skills TEXT,        -- stored as JSON text (SQLite has no native list type)
                    experience TEXT,    -- stored as JSON text
                    education TEXT,     -- stored as JSON text
                    filename TEXT,
                    parsed_at TEXT
                )
                """
            )

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def save_resume(self, data: Dict) -> int:
        """Inserts one parsed resume and returns its new database ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO resumes (name, email, phone, skills, experience, education, filename, parsed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.get("name", "Unknown"),
                    data.get("email", ""),
                    data.get("phone", ""),
                    json.dumps(data.get("skills", [])),       # list -> JSON string for storage
                    json.dumps(data.get("experience", [])),
                    json.dumps(data.get("education", {})),
                    data.get("filename", ""),
                    datetime.utcnow().isoformat(),
                ),
            )
            return cursor.lastrowid

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def get_resume(self, resume_id: int) -> Optional[Dict]:
        """Fetches a single resume by its ID, or None if it doesn't exist."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
            return self._row_to_dict(row) if row else None

    def get_resumes(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Fetches a page of resumes, most recently parsed first."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM resumes ORDER BY parsed_at DESC LIMIT ? OFFSET ?", (limit, offset)
            ).fetchall()
            return [self._row_to_dict(r) for r in rows]

    def search_resumes(self, query: str) -> List[Dict]:
        """Simple keyword search across name, email, and skills columns."""
        like = f"%{query}%"
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM resumes WHERE name LIKE ? OR email LIKE ? OR skills LIKE ?",
                (like, like, like),
            ).fetchall()
            return [self._row_to_dict(r) for r in rows]

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete_resume(self, resume_id: int) -> bool:
        """Deletes a resume by ID. Returns True if something was actually deleted."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # ANALYTICS HELPERS
    # ------------------------------------------------------------------
    def get_analytics(self) -> Dict:
        """Returns simple aggregate stats: total resumes, unique skills, top skills."""
        from collections import Counter

        with self._connect() as conn:
            rows = conn.execute("SELECT skills FROM resumes").fetchall()

        all_skills = []
        for row in rows:
            all_skills.extend(json.loads(row["skills"] or "[]"))

        top_skills = Counter(all_skills).most_common(10)

        return {
            "total_resumes": len(rows),
            "total_unique_skills": len(set(all_skills)),
            "top_skills": [{"skill": s, "count": c} for s, c in top_skills],
        }

    # ------------------------------------------------------------------
    # INTERNAL HELPER
    # ------------------------------------------------------------------
    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        """Converts a raw SQLite row into a clean Python dict (decoding the JSON columns back into lists/dicts)."""
        return {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "phone": row["phone"],
            "skills": json.loads(row["skills"] or "[]"),
            "experience": json.loads(row["experience"] or "[]"),
            "education": json.loads(row["education"] or "{}"),
            "filename": row["filename"],
            "parsed_at": row["parsed_at"],
        }
