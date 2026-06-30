"""
analytics.py
============
Turns raw resume data sitting in the database into useful INSIGHTS:
- how many resumes total
- which skills are most common
- which job titles / institutions show up most
- a month-by-month timeline of how many resumes were parsed
- simple "talent pool" breakdown (experience buckets, education levels)
- finds resumes that are SIMILAR to a given one (shared skills)

NOTE: kept dependency-free on purpose (no pandas/sklearn) so it runs
anywhere with just the Python standard library -- nothing extra to install.
"""

from collections import Counter
from datetime import datetime, timedelta
from typing import Dict, List

from src.database import DatabaseService


class AnalyticsEngine:
    def __init__(self, db: DatabaseService = None):
        # Accept an existing DatabaseService (useful for tests) or create a fresh one
        self.db = db or DatabaseService()

    # ------------------------------------------------------------------
    def get_dashboard_metrics(self, limit: int = 1000) -> Dict:
        """
        The main "overview" function -- everything the Analytics tab
        in the Streamlit app needs in ONE call.
        """
        resumes = self.db.get_resumes(limit=limit)

        if not resumes:
            return self._empty_metrics()

        # --- Skills ---
        all_skills: List[str] = []
        for r in resumes:
            all_skills.extend(r.get("skills", []))
        top_skills = Counter(all_skills).most_common(10)

        # --- Job titles (from experience entries) ---
        titles = [
            exp.get("title", "").strip()
            for r in resumes
            for exp in r.get("experience", [])
            if exp.get("title")
        ]
        top_titles = Counter(titles).most_common(5)

        # --- Institutions (from education) ---
        institutions = [
            r.get("education", {}).get("institution", "").strip()
            for r in resumes
            if r.get("education", {}).get("institution")
        ]
        top_institutions = Counter(institutions).most_common(5)

        return {
            "total_resumes": len(resumes),
            "total_unique_skills": len(set(all_skills)),
            "top_skills": [{"skill": s, "count": c} for s, c in top_skills],
            "top_titles": [{"title": t, "count": c} for t, c in top_titles],
            "top_institutions": [{"institution": i, "count": c} for i, c in top_institutions],
            "timeline": self._monthly_timeline(resumes),
            "generated_at": datetime.now().isoformat(),
        }

    def _empty_metrics(self) -> Dict:
        """Used when there's no data yet, so the dashboard doesn't crash on an empty database."""
        return {
            "total_resumes": 0,
            "total_unique_skills": 0,
            "top_skills": [],
            "top_titles": [],
            "top_institutions": [],
            "timeline": [],
            "generated_at": datetime.now().isoformat(),
        }

    def _monthly_timeline(self, resumes: List[Dict], months: int = 6) -> List[Dict]:
        """Counts how many resumes were parsed in each of the last N months."""
        now = datetime.now()
        timeline = []
        for i in range(months):
            month_dt = now - timedelta(days=30 * i)
            month_str = month_dt.strftime("%Y-%m")
            count = sum(1 for r in resumes if str(r.get("parsed_at", "")).startswith(month_str))
            timeline.append({"month": month_str, "count": count})
        return list(reversed(timeline))   # oldest month first, for nicer charts

    # ------------------------------------------------------------------
    def get_similar_candidates(self, resume_id: int, top_n: int = 5) -> Dict:
        """
        Finds OTHER resumes in the database that share the most skills with
        a given resume. Useful for "find me more people like this candidate".
        """
        target = self.db.get_resume(resume_id)
        if not target:
            return {"error": "Resume not found"}

        target_skills = set(s.lower() for s in target.get("skills", []))
        candidates = []

        for r in self.db.get_resumes(limit=500):
            if r["id"] == resume_id:
                continue
            shared = target_skills & set(s.lower() for s in r.get("skills", []))
            if shared:
                candidates.append({
                    "id": r["id"],
                    "name": r["name"],
                    "shared_skill_count": len(shared),
                    "shared_skills": sorted(shared),
                })

        candidates.sort(key=lambda c: c["shared_skill_count"], reverse=True)
        return {
            "candidate": target["name"],
            "similar_candidates": candidates[:top_n],
        }

    # ------------------------------------------------------------------
    def get_talent_pool_summary(self) -> Dict:
        """A simple breakdown of the whole candidate pool by education level."""
        resumes = self.db.get_resumes(limit=1000)
        education_levels = {"bachelor": 0, "master": 0, "phd": 0, "unknown": 0}

        for r in resumes:
            degree = r.get("education", {}).get("degree", "").lower()
            if "phd" in degree or "doctor" in degree:
                education_levels["phd"] += 1
            elif "master" in degree or "m.s" in degree or "mba" in degree:
                education_levels["master"] += 1
            elif "bachelor" in degree or "b.s" in degree or "b.a" in degree:
                education_levels["bachelor"] += 1
            else:
                education_levels["unknown"] += 1

        return {
            "total_candidates": len(resumes),
            "education_breakdown": education_levels,
        }
