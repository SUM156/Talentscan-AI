"""
skills.py
=========
Responsible for ONE job: finding which skills (Python, AWS, SQL, etc.)
are mentioned inside a piece of resume text, and grouping them into
categories (Programming Languages, Cloud & DevOps, etc).

The list of known skills lives in data/skills.json so you can add new
skills WITHOUT touching any Python code.
"""

import json   # to read the skills.json file
import re     # to safely search for skill words inside text
from typing import Dict, List

from src import config   # gives us the path to data/skills.json


class SkillExtractor:
    def __init__(self):
        # Load the skills database once when the class is created.
        # Format: { "Category Name": ["skill1", "skill2", ...], ... }
        with open(config.SKILLS_FILE, "r", encoding="utf-8") as f:
            self.skill_db: Dict[str, List[str]] = json.load(f)

        # Flatten the database into a single lookup dictionary:
        # { "python": "Programming Languages", "react": "Web Development", ... }
        # This makes searching MUCH faster than looping through categories every time.
        self.all_skills = {
            skill.lower(): category
            for category, skills in self.skill_db.items()
            for skill in skills
        }

    def extract_skills(self, text: str) -> List[str]:
        """
        Scans the given text and returns every known skill that appears in it.
        Uses word-boundary regex (\b) so "java" doesn't accidentally match
        inside "javascript".
        """
        text_lower = text.lower()
        found = set()  # use a set to automatically avoid duplicate skills

        for skill in self.all_skills:
            # (?<![\w]) and (?![\w]) = "not preceded/followed by a letter/number"
            # this is a manual word-boundary check that also works for skills
            # containing dots or pluses, e.g. "c++", "node.js"
            pattern = r"(?<![\w])" + re.escape(skill) + r"(?![\w])"
            if re.search(pattern, text_lower):
                found.add(skill)

        return sorted(found)

    def categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """
        Groups a flat list of skills into their categories, e.g.
        ["python", "react"] -> {"Programming Languages": ["python"], "Web Development": ["react"]}
        """
        categorized: Dict[str, List[str]] = {}
        for skill in skills:
            category = self.all_skills.get(skill.lower(), "Other")
            categorized.setdefault(category, []).append(skill)
        return categorized

    def get_skill_match_score(self, required: List[str], candidate: List[str]) -> float:
        """
        Compares a job's required skills against a candidate's skills and
        returns a score between 0.0 (no match) and 1.0 (perfect match).
        Used by matcher.py for job-matching.
        """
        if not required:
            return 0.0

        required_set = {s.lower() for s in required}
        candidate_set = {s.lower() for s in candidate}
        matched = required_set & candidate_set   # set intersection = common skills

        return len(matched) / len(required_set)
