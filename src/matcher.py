"""
matcher.py
==========
Compares a parsed resume against a job description and tells you:
- how good the match is (as a percentage)
- which required skills the candidate HAS
- which required skills the candidate is MISSING

Also has a helper to rank many resumes against one job posting,
useful for screening a big pile of CVs quickly.
"""

from typing import Dict, List

from src.skills import SkillExtractor


class JobMatcher:
    def __init__(self):
        self.skill_extractor = SkillExtractor()

    def match(self, resume: Dict, job_description: str) -> Dict:
        """
        Step 1: pull out every "known skill" mentioned in the job description
                 (we treat that as the list of "required" skills).
        Step 2: compare it against the candidate's already-extracted skills.
        Step 3: build a result dict with score + matched/missing skill lists.
        """
        required_skills = self.skill_extractor.extract_skills(job_description)
        candidate_skills = resume.get("skills", [])

        score = self.skill_extractor.get_skill_match_score(required_skills, candidate_skills)

        # set intersection = skills present in both lists
        matched = sorted(set(s.lower() for s in required_skills) & set(s.lower() for s in candidate_skills))
        # set difference = required skills the candidate does NOT have
        missing = sorted(set(s.lower() for s in required_skills) - set(s.lower() for s in candidate_skills))

        return {
            "match_score": round(score * 100, 1),   # convert 0-1 score into a 0-100 percentage
            "matched_skills": matched,
            "missing_skills": missing,
            "required_skills": required_skills,
        }

    def rank_resumes(self, resumes: List[Dict], job_description: str) -> List[Dict]:
        """
        Runs match() against every resume in the list, attaches the result,
        then sorts so the BEST match appears first. Handy for a "Top Candidates" view.
        """
        ranked = []
        for resume in resumes:
            result = self.match(resume, job_description)
            ranked.append({**resume, "match": result})

        ranked.sort(key=lambda r: r["match"]["match_score"], reverse=True)
        return ranked
