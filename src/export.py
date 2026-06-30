"""
export.py
=========
Converts parsed resume data into downloadable formats: JSON and CSV.
Kept intentionally tiny — uses only Python's built-in `json` and `csv`
modules, so there's nothing extra to install.
"""

import csv
import json
from io import StringIO
from typing import Dict, List


class ExportService:
    def to_json(self, data: Dict) -> str:
        """Pretty-prints any dict as a JSON string (indent=2 makes it human-readable)."""
        return json.dumps(data, indent=2, default=str)

    def to_csv(self, resumes: List[Dict]) -> str:
        """
        Converts a list of resume dicts into one CSV string.
        Only the most useful columns are included; `extrasaction='ignore'`
        means any extra keys in the dict (like 'experience') are simply skipped.
        """
        if not resumes:
            return ""

        buffer = StringIO()
        fieldnames = ["name", "email", "phone", "skills", "filename"]
        writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()

        for r in resumes:
            row = dict(r)
            row["skills"] = ", ".join(row.get("skills", []))   # flatten list -> comma string for CSV
            writer.writerow(row)

        return buffer.getvalue()
