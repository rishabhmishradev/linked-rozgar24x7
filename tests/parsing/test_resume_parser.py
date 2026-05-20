from __future__ import annotations

import unittest

from app.parsing.jd_parser import parse_job_description
from app.parsing.resume_parser import ResumeParser
from app.parsing.section_detector import detect_sections
from app.parsing.text_extractor import normalize_whitespace


SAMPLE_RESUME = """John Doe
john.doe@example.com | +1 555-123-4567 | https://linkedin.com/in/johndoe

PROFESSIONAL SUMMARY:
Backend engineer with 6 years of experience building high-scale APIs.

SKILLS:
Python, FastAPI, PostgreSQL, Docker, AWS, CI/CD

EXPERIENCE:
Senior Software Engineer, Example Inc, 2021 - Present
- Built ATS scoring pipelines for 2M resumes per month.
Software Engineer, Legacy Labs, 2018 - 2021
- Developed REST APIs and search systems.

EDUCATION:
Bachelor of Technology in Computer Science, 2018
"""


class TestParsingLayer(unittest.TestCase):
    def test_whitespace_normalization(self) -> None:
        text = "A\u00a0\u00a0B\n\n\nC"
        self.assertEqual(normalize_whitespace(text), "A B\n\nC")

    def test_section_detection(self) -> None:
        sections = detect_sections(SAMPLE_RESUME)
        self.assertIn("summary", sections)
        self.assertIn("skills", sections)
        self.assertIn("experience", sections)
        self.assertIn("education", sections)

    def test_section_detection_does_not_misclassify_education_sentence(self) -> None:
        resume = """Jane Doe
WORK EXPERIENCE
Resume Worded, New York, NY
09/2015 - Present
Education technology startup with 50+ employees and $100m+ annual revenue
Senior Machine Learning Engineer
●
Supervised a 10-man team that built a machine learning system and improved reliability by 30%.

EDUCATION
Resume Worded University
Bachelor of Science
"""
        sections = detect_sections(resume)
        self.assertIn("experience", sections)
        self.assertIn("education", sections)
        self.assertIn("Education technology startup", sections["experience"])
        self.assertNotIn("Education technology startup", sections["education"])

    def test_resume_parser_core_entities(self) -> None:
        result = ResumeParser().parse_text(SAMPLE_RESUME)
        contact = result.entities["contact"]
        skills = result.entities["skills"]

        self.assertEqual(contact["email"], "john.doe@example.com")
        self.assertEqual(contact["name"], "John Doe")
        self.assertGreaterEqual(result.entities["total_experience_years"], 5)
        self.assertIn("python", skills)
        self.assertIn("score", skills["python"])
        self.assertIn("source", skills["python"])
        self.assertIn("frequency", skills["python"])
        self.assertGreaterEqual(result.metadata["completeness_score"], 0.54)
        self.assertGreaterEqual(result.metadata["parsing_confidence"], 0.8)
        self.assertEqual(result.metadata["estimated_seniority"], "senior")
        self.assertGreaterEqual(len(result.entities["experience"]), 1)
        self.assertIn("header", result.entities["experience"][0])

    def test_parse_job_description(self) -> None:
        jd = (
            "We are hiring a Senior Python Engineer. "
            "You will design and build scalable APIs. "
            "Preferred: Kubernetes exposure."
        )
        parsed = parse_job_description(jd)
        self.assertEqual(parsed["seniority"], "senior")
        self.assertIn("python", parsed["skills_required"])
        self.assertIn("kubernetes", parsed["skills_optional"])
        self.assertGreaterEqual(len(parsed["responsibilities"]), 1)
        self.assertGreater(parsed["importance"].get("python", 0), 0.0)
        self.assertLessEqual(parsed["importance"].get("python", 0), 1.0)

    def test_hybrid_skill_graph_inference(self) -> None:
        resume = """Jane Smith
jane@x.com

EXPERIENCE:
ML Engineer, Vision AI, 2022 - Present
- Built CNN model using PyTorch for image classification.
"""
        result = ResumeParser().parse_text(resume)
        skills = set(result.entities["skills"].keys())
        self.assertIn("cnn", skills)
        self.assertIn("pytorch", skills)
        self.assertIn("deep learning", skills)

    def test_jd_mismatch_penalty_for_irrelevant_skill(self) -> None:
        resume = """Alex Dev
alex@example.com

SKILLS:
PHP, WordPress, HTML

EXPERIENCE:
Software Developer, Web Co, 2019 - Present
- Built WordPress websites for small businesses.
"""
        jd = {
            "skills_required": ["machine learning", "python", "pytorch"],
            "skills_optional": ["tensorflow"],
        }
        result = ResumeParser().parse_text(resume, jd_context=jd)
        skills = result.entities["skills"]
        self.assertIn("wordpress", skills)
        self.assertGreater(skills["wordpress"]["penalty"], 0.0)


if __name__ == "__main__":
    unittest.main()
