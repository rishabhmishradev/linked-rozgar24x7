"""Test the integrated layout-aware parsing pipeline via ResumeParser."""
import json
import logging
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(name)s %(levelname)s: %(message)s")

from app.parsing.resume_parser import ResumeParser

def main():
    test_files = list(Path(".").glob("test_resume*.pdf"))
    if not test_files:
        # Try samples dir
        test_files = list(Path("samples").glob("*.pdf"))[:1]
    if not test_files:
        print("No test PDF found. Place a test_resume.pdf in the project root.")
        sys.exit(1)

    for test_file in test_files[:1]:
        print(f"\n{'='*70}")
        print(f"PARSING: {test_file}")
        print(f"{'='*70}\n")

        parser = ResumeParser()
        result = parser.parse_file(test_file)
        output = result.to_dict()

        # Validate structure
        assert "raw_text" in output, "Missing raw_text"
        assert "sections" in output, "Missing sections"
        assert "entities" in output, "Missing entities"
        assert "metadata" in output, "Missing metadata"

        entities = output["entities"]
        metadata = output["metadata"]

        print(f"Pipeline used: {metadata.get('pipeline', 'text_based (legacy)')}")
        print(f"Sections: {list(output['sections'].keys())}")
        print(f"Completeness: {metadata.get('completeness_score', 'N/A')}")
        print(f"Confidence: {metadata.get('parsing_confidence', 'N/A')}")

        # Contact
        contact = entities.get("contact", {})
        print(f"\n--- Contact ---")
        print(f"  Name:     {contact.get('name', 'N/A')}")
        print(f"  Email:    {contact.get('email', 'N/A')}")
        print(f"  Phone:    {contact.get('phone', 'N/A')}")
        print(f"  LinkedIn: {contact.get('linkedin', 'N/A')}")
        print(f"  GitHub:   {contact.get('github', 'N/A')}")

        # Experience
        experience = entities.get("experience", [])
        print(f"\n--- Experience ({len(experience)} entries) ---")
        for i, exp in enumerate(experience):
            role = exp.get("role", exp.get("text", "N/A"))
            company = exp.get("company", "N/A")
            duration = exp.get("duration", "N/A")
            bullets = exp.get("bullets", exp.get("description", []))
            skills = exp.get("skills_inferred", [])
            print(f"  [{i+1}] {role} @ {company} ({duration})")
            for b in bullets[:3]:
                print(f"      • {b[:80]}...")
            if skills:
                print(f"      Skills: {', '.join(skills[:5])}")

        # Skills
        skills = entities.get("skills", {})
        if isinstance(skills, dict):
            print(f"\n--- Skills ({len(skills)} scored) ---")
            for name, data in list(skills.items())[:10]:
                conf = data.get("confidence", "?") if isinstance(data, dict) else "?"
                print(f"  {name}: confidence={conf}")
        elif isinstance(skills, list):
            print(f"\n--- Skills ({len(skills)} items) ---")
            for s in skills[:10]:
                print(f"  {s}")

        # Education
        education = entities.get("education", [])
        print(f"\n--- Education ({len(education)} entries) ---")
        for edu in education:
            print(f"  {edu.get('text', edu.get('degree', 'N/A'))}")

        # Projects
        projects = entities.get("projects", [])
        print(f"\n--- Projects ({len(projects)} entries) ---")
        for proj in projects:
            print(f"  {proj.get('text', proj.get('name', 'N/A'))}")

        print(f"\n--- Metadata ---")
        print(f"  Experience years: {entities.get('total_experience_years', 'N/A')}")
        print(f"  Keywords: {entities.get('keywords', [])[:5]}")

        # Write full output
        out_path = Path("parsed_output.json")
        out_path.write_text(json.dumps(output, indent=2, default=str))
        print(f"\nFull JSON written to {out_path}")

if __name__ == "__main__":
    main()
