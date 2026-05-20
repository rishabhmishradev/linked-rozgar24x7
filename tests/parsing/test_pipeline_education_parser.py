from __future__ import annotations

from app.parsing.pipeline import LayoutAwareResumeParser


def test_parse_edu_block_keeps_city_out_of_degree() -> None:
    block = [
        "Vellore Institute of Technology",
        "Bhopal",
        "Bachelor of Technology,Computer Science(Education Technology)",
        "Sep. 2023 – May 2027",
    ]

    parsed = LayoutAwareResumeParser._parse_edu_block(block)

    assert parsed["institution"] == "Vellore Institute of Technology"
    assert parsed["degree"] == "Bachelor of Technology,Computer Science(Education Technology)"
    assert parsed["year"] == "2023-2027"


def test_parse_edu_block_splits_degree_and_institution_on_pipe() -> None:
    block = [
        "B.Tech, Computer Science (Cybersecurity) | LNCTS, Bhopal",
        "2021 – 2025   CGPA 8.31 / 10",
    ]

    parsed = LayoutAwareResumeParser._parse_edu_block(block)

    assert parsed["degree"] == "B.Tech, Computer Science (Cybersecurity)"
    assert parsed["institution"] == "LNCTS, Bhopal"
    assert parsed["year"] == "2021-2025"


def test_extract_explicit_skills_from_wrapped_category_lines() -> None:
    skills_text = """
Technical: MS Excel (Pivot Tables, Charts, Basic Statistics), MS PowerPoint, MS Word, Canva, Google
Analytics, Campaign Manager 360, Data Visualization
Business & Management: Project Management, Leadership, Team Collaboration, Strategic Planning, Event
Management, Marketing Strategy, Data Analysis, Communication, Problem-Solving, Time Management
"""

    parsed = LayoutAwareResumeParser._extract_explicit_skills_from_section(skills_text)

    assert "excel" in parsed
    assert "google analytics" in parsed
    assert "campaign manager 360" in parsed
    assert "project management" in parsed
    assert "event management" in parsed
    assert "pivot tables" not in parsed
    assert "charts" not in parsed


def test_extract_explicit_skills_from_newline_list_format() -> None:
    skills_text = """
Adv. Excel
Python & EDA
Tableau
Power BI
SQL
Machine Learning
Deep Learning
NLP
Computer Vision
Guesstimates & Puzzles
"""

    parsed = LayoutAwareResumeParser._extract_explicit_skills_from_section(skills_text)

    assert "excel" in parsed
    assert "python" in parsed
    assert "exploratory data analysis" in parsed
    assert "tableau" in parsed
    assert "power bi" in parsed
    assert "sql" in parsed
    assert "machine learning" in parsed
    assert "deep learning" in parsed
    assert "natural language processing" in parsed
    assert "computer vision" in parsed


def test_extract_explicit_skills_merges_wrapped_skill_phrase() -> None:
    skills_text = """
Dashboard
Development
MS Excel
Advanced Excel
"""

    parsed = LayoutAwareResumeParser._extract_explicit_skills_from_section(skills_text)

    assert "dashboard development" in parsed
    assert "dashboard" not in parsed
    assert "development" not in parsed
    assert "excel" in parsed


def test_extract_explicit_skills_ignores_category_prefix_labels() -> None:
    skills_text = """
Languages & Tools : Python, C++, Java, SQL, Git/GitHub, AWS
AI & Data Science : Supervised/Deep Learning, Data Preprocessing, Model Evaluation
"""

    parsed = LayoutAwareResumeParser._extract_explicit_skills_from_section(skills_text)

    assert "python" in parsed
    assert "sql" in parsed
    assert "data preprocessing" in parsed
    assert "model evaluation" in parsed

    assert "languages & tools : python" not in parsed
    assert "ai & data science : supervised/deep learning" not in parsed


def test_consolidate_experience_entries_merges_fragmented_pairs() -> None:
    parser = LayoutAwareResumeParser(enable_section_llm=False)

    entries = [
        {
            "header": "Associate Director | Geekster",
            "role": "Associate Director",
            "company": "Geekster",
            "duration": "Oct 2022 - Present",
            "start_date": "Oct 2022",
            "end_date": "Present",
            "bullets": [],
            "years": ["2022"],
            "date_ranges": [("2022", "Present")],
            "skills_inferred": [],
            "link": None,
        },
        {
            "header": "Operations & Curriculum (Data Science)",
            "role": "Operations & Curriculum (Data Science)",
            "company": "",
            "duration": "",
            "start_date": "",
            "end_date": "",
            "bullets": ["Designed and executed operations for Full Stack and Data Science."],
            "years": [],
            "date_ranges": [],
            "skills_inferred": [],
            "link": None,
        },
    ]

    merged = parser._consolidate_experience_entries(entries)

    assert len(merged) == 1
    assert "associate director" in merged[0]["role"].lower()
    assert "operations & curriculum" in merged[0]["role"].lower()
    assert merged[0]["company"] == "Geekster"
    assert len(merged[0]["bullets"]) == 1
