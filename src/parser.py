"""
parser.py
=========
This is the CORE engine of TalentScan AI.
Its job: take a resume file (PDF / DOCX / TXT) and turn it into clean,
structured data: name, email, phone, skills, experience, education.

How it works (step by step):
1. read_file()        -> reads the raw text out of whatever file type was uploaded
2. _extract_*()        -> a set of small "detective" functions, each one hunts for
                           ONE specific piece of information using regex (pattern matching)
3. parse_resume()      -> the main function you call from outside; it runs all the
                           detective functions together and returns one dictionary
"""

import re                                  # regex = pattern matching, used to "search" for emails/phones/etc inside text
from pathlib import Path                   # helps us safely work with file paths and extensions
from typing import Dict, List, Union, BinaryIO   # just for type hints (so the code is self-documenting)

from src.skills import SkillExtractor      # our own skill-detection helper (see skills.py)

# ---------------------------------------------------------------------------
# REGEX PATTERNS (compiled once, reused many times = faster)
# ---------------------------------------------------------------------------
# Matches things like "john.doe@email.com"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Matches phone numbers in many common formats: +1-555-123-4567, (021) 1234567, etc.
PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}")

# Matches any 4-digit year starting with 19 or 20 (e.g. 1998, 2024)
YEAR_RE = re.compile(r"(19|20)\d{2}")


class ResumeParser:
    """Main class responsible for turning a resume file into structured data."""

    def __init__(self):
        # We create ONE SkillExtractor and reuse it for every resume we parse
        # (loading the skills database from disk only once is faster).
        self.skill_extractor = SkillExtractor()

    # ------------------------------------------------------------------
    # STEP 1: READ THE FILE
    # ------------------------------------------------------------------
    def read_file(self, file: Union[BinaryIO, str, Path], filename: str) -> str:
        """
        Looks at the file extension (.pdf / .docx / .txt) and calls the
        correct reader. Returns plain text either way, so the rest of the
        code never has to care what file format the resume was.
        """
        ext = Path(filename).suffix.lower()

        if ext == ".txt":
            data = file.read()
            # .txt files can come in as bytes (from an upload) or str (from tests) -- handle both
            return data.decode("utf-8", errors="ignore") if isinstance(data, bytes) else data

        if ext == ".pdf":
            return self._read_pdf(file)

        if ext == ".docx":
            return self._read_docx(file)

        # If it's none of the supported types, fail loudly with a clear message
        raise ValueError(f"Unsupported file type: {ext}")

    def _read_pdf(self, file) -> str:
        """Extracts all text from a PDF, page by page, using the 'pypdf' library."""
        try:
            from pypdf import PdfReader
        except ImportError:
            # Friendly error if the user forgot to install dependencies
            raise ImportError("pypdf is required to parse PDF files. Install with: pip install pypdf")

        reader = PdfReader(file)
        # page.extract_text() can return None for blank/image pages -> "or \"\"" guards against that
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    def _read_docx(self, file) -> str:
        """Extracts all text from a Word (.docx) file, paragraph by paragraph."""
        try:
            import docx
        except ImportError:
            raise ImportError("python-docx is required to parse DOCX files. Install with: pip install python-docx")

        document = docx.Document(file)
        return "\n".join(p.text for p in document.paragraphs)

    # ------------------------------------------------------------------
    # STEP 2: EXTRACT EACH FIELD ("DETECTIVE" FUNCTIONS)
    # ------------------------------------------------------------------
    def _extract_name(self, text: str) -> str:
        """
        Heuristic (best-guess) approach: a resume's name is almost always the
        FIRST short line of text that is NOT an email and NOT a phone number.
        """
        for line in text.strip().splitlines():
            line = line.strip()
            if line and not EMAIL_RE.search(line) and not PHONE_RE.search(line):
                if len(line.split()) <= 5:   # names are short (max ~5 words)
                    return line
        return "Unknown"

    def _extract_email(self, text: str) -> str:
        """Finds the first email address in the resume text."""
        match = EMAIL_RE.search(text)
        return match.group(0) if match else ""

    def _extract_phone(self, text: str) -> str:
        """Finds the first phone number in the resume text."""
        match = PHONE_RE.search(text)
        return match.group(0).strip() if match else ""

    def _extract_skills(self, text: str) -> List[str]:
        """Delegates skill detection to SkillExtractor (keeps this file simple)."""
        return self.skill_extractor.extract_skills(text)

    def _extract_experience(self, text: str) -> List[Dict]:
        """
        Looks for a block of text that starts after a line containing the
        word "experience" and ends when a line containing "education" appears.
        Inside that block, every line that looks like a job entry
        (has "at", a dash, or a year) gets captured.
        """
        experience = []
        lines = text.splitlines()
        exp_section = False   # flag: are we currently "inside" the experience section?

        for line in lines:
            # Detect the start of the Experience section (short header lines only)
            if re.search(r"experience", line, re.IGNORECASE) and len(line.split()) <= 3:
                exp_section = True
                continue

            # Detect the start of the Education section -> stop collecting experience
            if re.search(r"education", line, re.IGNORECASE) and len(line.split()) <= 3:
                exp_section = False

            if exp_section and line.strip():
                years = YEAR_RE.findall(line)
                # A line "looks like" a job entry if it has "at", a dash, or a year in it
                if " at " in line or "-" in line or years:
                    parts = re.split(r"\s+at\s+", line, flags=re.IGNORECASE)
                    title = parts[0].strip()
                    company = parts[1].strip() if len(parts) > 1 else ""
                    experience.append({"title": title, "company": company, "raw": line.strip()})

        return experience

    def _extract_education(self, text: str) -> Dict:
        """
        Looks for a degree keyword (Bachelor, Master, PhD, B.S., M.S., MBA...),
        then separately looks for an institution name (University/Institute/College),
        then looks for a graduation year near the degree.
        """
        education = {}

        # \b = word boundary -> prevents matching "M" + "A" hidden inside words like "email"
        degree_pattern = r"\b(Bachelor(?:'s)?|Master(?:'s)?|PhD|Ph\.D\.?|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|MBA)\b[^\n,]*"
        match = re.search(degree_pattern, text, re.IGNORECASE)
        if match:
            education["degree"] = match.group(0).strip()

        # Captures the word(s) right before "University/Institute/College" too,
        # e.g. "Stanford University" instead of just "University"
        inst_match = re.search(
            r"([A-Z][\w&.\- ]*?\s)?(University|Institute|College)[^\n,]*", text
        )
        if inst_match:
            education["institution"] = inst_match.group(0).strip()

        # Search for a year AFTER the degree match (so we don't pick up an unrelated year)
        year_match = YEAR_RE.search(text[match.end():] if match else text)
        if year_match:
            education["year"] = year_match.group(0)

        return education

    # ------------------------------------------------------------------
    # STEP 3: PUBLIC ENTRY POINT - call this from outside the class
    # ------------------------------------------------------------------
    def parse_resume(self, file: Union[BinaryIO, str, Path], filename: str) -> Dict:
        """
        Main function. Reads the file, runs every extractor, and returns
        one clean dictionary with everything we found.
        """
        text = self.read_file(file, filename)
        skills = self._extract_skills(text)

        return {
            "filename": filename,
            "name": self._extract_name(text),
            "email": self._extract_email(text),
            "phone": self._extract_phone(text),
            "skills": skills,
            "skills_categorized": self.skill_extractor.categorize_skills(skills),
            "experience": self._extract_experience(text),
            "education": self._extract_education(text),
            "raw_text": text,   # kept in case caller wants the full original text
        }
