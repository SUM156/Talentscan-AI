import io

import pytest

from src.parser import ResumeParser


@pytest.fixture
def parser():
    return ResumeParser()


SAMPLE = b"""John Doe
john.doe@email.com
+1-555-123-4567

Summary: Experienced software engineer with 5 years of Python development.

Skills: Python, JavaScript, React, SQL, AWS

Experience:
Senior Engineer at Tech Corp (2020-2023)
Developed full-stack applications

Education:
B.S. Computer Science, Stanford University, 2020
"""


def test_extract_email(parser):
    text = SAMPLE.decode()
    assert parser._extract_email(text) == "john.doe@email.com"


def test_extract_phone(parser):
    text = SAMPLE.decode()
    assert "555" in parser._extract_phone(text)


def test_extract_skills(parser):
    text = SAMPLE.decode()
    skills = parser._extract_skills(text)
    assert "python" in skills
    assert "react" in skills


def test_extract_education(parser):
    text = SAMPLE.decode()
    edu = parser._extract_education(text)
    assert "Stanford" in edu.get("institution", "")


def test_parse_resume_full(parser):
    result = parser.parse_resume(io.BytesIO(SAMPLE), "resume.txt")
    assert result["email"] == "john.doe@email.com"
    assert "python" in result["skills"]
