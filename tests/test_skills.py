from src.skills import SkillExtractor


def test_extract_skills():
    extractor = SkillExtractor()
    skills = extractor.extract_skills("I know Python, JavaScript and React. Also AWS.")
    assert "python" in skills
    assert "aws" in skills


def test_categorize_skills():
    extractor = SkillExtractor()
    categorized = extractor.categorize_skills(["python", "react", "aws"])
    assert "Programming Languages" in categorized
    assert "Web Development" in categorized


def test_match_score():
    extractor = SkillExtractor()
    score = extractor.get_skill_match_score(["python", "java", "sql"], ["python", "sql", "react"])
    assert round(score, 2) == round(2 / 3, 2)
