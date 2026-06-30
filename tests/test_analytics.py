"""Tests for analytics.py — verifies dashboard metrics and similar-candidate logic."""
import tempfile

import pytest

from src.database import DatabaseService
from src.analytics import AnalyticsEngine


@pytest.fixture
def db():
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    return DatabaseService(db_path=tmp.name)


@pytest.fixture
def analytics(db):
    return AnalyticsEngine(db)


def test_empty_metrics(analytics):
    metrics = analytics.get_dashboard_metrics()
    assert metrics["total_resumes"] == 0
    assert metrics["top_skills"] == []


def test_dashboard_metrics(db, analytics):
    db.save_resume({"name": "A", "email": "a@x.com", "skills": ["python", "sql"]})
    db.save_resume({"name": "B", "email": "b@x.com", "skills": ["python", "react"]})

    metrics = analytics.get_dashboard_metrics()
    assert metrics["total_resumes"] == 2
    skills = [s["skill"] for s in metrics["top_skills"]]
    assert "python" in skills


def test_similar_candidates(db, analytics):
    id_a = db.save_resume({"name": "A", "email": "a@x.com", "skills": ["python", "sql"]})
    db.save_resume({"name": "B", "email": "b@x.com", "skills": ["python", "react"]})

    result = analytics.get_similar_candidates(id_a)
    assert result["candidate"] == "A"
    assert len(result["similar_candidates"]) == 1
    assert result["similar_candidates"][0]["name"] == "B"
