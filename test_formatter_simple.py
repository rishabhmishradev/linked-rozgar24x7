#!/usr/bin/env python
"""Quick test of resume formatter functionality (isolated)."""

import sys
import io
from pathlib import Path

# Sample generated resume data
sample_resume = {
    "summary": "Results-driven Software Engineer with 5+ years of experience building scalable applications using Python, JavaScript, and cloud technologies. Proven track record of delivering high-impact solutions and mentoring junior developers.",
    "experience": [
        {
            "title": "Senior Software Engineer",
            "company": "Tech Corp",
            "duration": "2021 - Present",
            "bullets": [
                "Led migration of monolithic application to microservices architecture, reducing latency by 40%",
                "Implemented CI/CD pipeline using GitHub Actions, reducing deployment time from 4 hours to 15 minutes",
                "Mentored 3 junior developers, improving team velocity by 25%"
            ]
        },
        {
            "title": "Software Engineer",
            "company": "StartupXYZ",
            "duration": "2019 - 2021",
            "bullets": [
                "Developed REST APIs handling 100K+ daily requests using FastAPI and PostgreSQL",
                "Optimized database queries, improving app response time by 60%",
                "Collaborated with product team to deliver 12+ features per sprint"
            ]
        }
    ],
    "projects": [
        {
            "name": "ML Resume Builder",
            "bullets": [
                "Built intelligent resume analyzer using Gemini API and Python",
                "Implemented validation rules to ensure ATS compliance",
                "Created web UI with Streamlit for easy user interaction"
            ],
            "technologies": ["Python", "Streamlit", "Google Gemini", "PostgreSQL"]
        },
        {
            "name": "Real-time Data Dashboard",
            "bullets": [
                "Designed scalable dashboard processing 1M+ events per hour",
                "Reduced query time from 30s to 2s with proper indexing",
                "Deployed using Docker and Kubernetes"
            ],
            "technologies": ["React", "Node.js", "PostgreSQL", "Kubernetes"]
        }
    ],
    "education": "B.S. Computer Science, State University (2019)",
    "skills": {
        "programming_languages": ["Python", "JavaScript", "TypeScript", "SQL"],
        "data_science": ["TensorFlow", "Scikit-learn", "Pandas", "NumPy"],
        "data_visualization": ["Matplotlib", "Seaborn", "Plotly"],
        "databases": ["PostgreSQL", "MongoDB", "Redis"],
        "tools": ["Git", "Docker", "Kubernetes", "AWS", "GCP"]
    },
    "certifications": [
        "AWS Certified Solutions Architect (2022)",
        "Google Cloud Professional Data Engineer (2023)"
    ]
}

# Import directly from the formatter module
sys.path.insert(0, str(Path(__file__).parent / 'app' / 'llm_engine'))

def test_resume_formatter():
    """Test the resume formatter functions."""
    print("=" * 80)
    print("Testing Resume Formatter")
    print("=" * 80)
    
    # Import the formatter module
    try:
        from resume_formatter import render_resume_text, generate_pdf_bytes
        print("✓ Successfully imported formatter module\n")
    except ImportError as e:
        print(f"✗ Failed to import formatter module: {e}")
        return False
    
    # Test 1: Plain text rendering
    print("✓ Test 1: Plain Text Rendering")
    print("-" * 40)
    try:
        text = render_resume_text(sample_resume)
        print(f"✓ Generated {len(text)} characters of plain text")
        print(f"\nFirst 300 characters:\n{text[:300]}\n")
    except Exception as e:
        print(f"✗ Plain text rendering failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 2: PDF generation
    print("\n✓ Test 2: PDF Generation (bytes)")
    print("-" * 40)
    try:
        pdf_bytes = generate_pdf_bytes(sample_resume, candidate_name="John Doe")
        print(f"✓ Generated PDF of {len(pdf_bytes)} bytes")
        
        # Save to disk for inspection
        output_path = Path(__file__).parent / "test_resume.pdf"
        output_path.write_bytes(pdf_bytes)
        print(f"✓ PDF saved to: {output_path}")
    except Exception as e:
        print(f"✗ PDF generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 3: Verify text content
    print("\n✓ Test 3: Content Verification")
    print("-" * 40)
    checks = [
        ("summary" in text.lower() or "results-driven" in text.lower(), "Summary section included"),
        ("EXPERIENCE" in text, "Experience section included"),
        ("PROJECTS" in text, "Projects section included"),
        ("SKILLS" in text, "Skills section included"),
        ("EDUCATION" in text, "Education section included"),
        ("CERTIFICATIONS" in text, "Certifications section included"),
        ("Python" in text, "Skills are rendered"),
        ("Tech Corp" in text, "Company names are rendered"),
        ("ML Resume Builder" in text, "Project names are rendered"),
    ]
    
    all_passed = True
    for passed, description in checks:
        status = "✓" if passed else "✗"
        print(f"{status} {description}")
        if not passed:
            all_passed = False
    
    return all_passed

if __name__ == "__main__":
    try:
        success = test_resume_formatter()
        print("\n" + "=" * 80)
        if success:
            print("✓ All tests passed!")
            sys.exit(0)
        else:
            print("✗ Some tests failed")
            sys.exit(1)
    except Exception as e:
        print(f"\n✗ Test suite error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
