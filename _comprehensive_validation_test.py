import json
import re
from pathlib import Path
from collections import defaultdict

from fastapi.testclient import TestClient
from app.api_server import app

# Get all PDFs from samples
samples_dir = Path("samples")
resume_files = sorted([f for f in samples_dir.glob("*.pdf")])

print(f"Found {len(resume_files)} resume files")
for i, f in enumerate(resume_files, 1):
    print(f"  {i}. {f.name}")

client = TestClient(app)
results = {}

# Define section headers we expect to find
EXPECTED_SECTIONS = {
    "summary", "professional_summary", "objective",
    "experience", "work_experience", "professional_experience",
    "projects", "project_experience", "key_projects",
    "education", "academics",
    "skills", "technical_skills", "competencies",
    "certifications", "certificates", "licenses",
    "other", "additional",
}

def validate_sections(entities):
    """Check which expected sections were found"""
    found = []
    missing = []
    for section in ["experience", "education", "skills"]:
        data = entities.get(section, [])
        if isinstance(data, list) and len(data) > 0:
            found.append(section)
        elif isinstance(data, dict) and len(data) > 0:
            found.append(section)
        else:
            missing.append(section)
    return found, missing

def validate_contact(entities):
    """Check if contact info was extracted"""
    contact = entities.get("contact", {})
    checks = {
        "has_name": bool(contact.get("name")),
        "has_email": bool(contact.get("email")),
        "has_phone": bool(contact.get("phone")),
    }
    return contact, checks

def validate_experience_entries(entities):
    """Check experience entries for required fields"""
    exp = entities.get("experience", [])
    if not isinstance(exp, list):
        return 0, []
    
    quality = []
    for i, entry in enumerate(exp):
        checks = {
            "has_role": bool(entry.get("role")),
            "has_company": bool(entry.get("company")),
            "has_bullets": len(entry.get("bullets", [])) > 0,
            "bullet_count": len(entry.get("bullets", [])),
        }
        quality.append(checks)
    return len(exp), quality

def validate_skills(entities):
    """Check skill extraction"""
    skills = entities.get("skills", {})
    skill_names = entities.get("skill_names", [])
    
    if isinstance(skills, dict):
        return len(skills), list(skills.keys())[:10]
    elif isinstance(skill_names, list):
        return len(skill_names), skill_names[:10]
    else:
        return 0, []

def validate_education(entities):
    """Check education entries"""
    edu = entities.get("education", [])
    if not isinstance(edu, list):
        return 0, []
    
    quality = []
    for entry in edu:
        checks = {
            "has_institution": bool(entry.get("institution")),
            "has_degree": bool(entry.get("degree")),
            "has_year": bool(entry.get("year")),
        }
        quality.append(checks)
    return len(edu), quality

def extract_structure_from_text(text):
    """Extract section structure from output text"""
    lines = text.splitlines()
    structure = {}
    current_section = None
    
    for line in lines:
        stripped = line.strip().upper()
        if stripped in {"EXPERIENCE", "PROJECTS", "EDUCATION", "SKILLS", "CERTIFICATIONS", "PROFESSIONAL SUMMARY", "SUMMARY"}:
            current_section = stripped.lower()
            structure[current_section] = []
        elif current_section and line.strip():
            structure[current_section].append(line.strip())
    
    return structure

def validate_output_format(optimized_text):
    """Check output text format"""
    checks = {
        "has_name_line": len(optimized_text.splitlines()) > 0 and optimized_text.splitlines()[0].strip() != "",
        "has_sections": any(s in optimized_text.upper() for s in ["EXPERIENCE", "SKILLS", "EDUCATION"]),
        "proper_bullets": optimized_text.count("-") > 3,
        "structure": extract_structure_from_text(optimized_text),
    }
    return checks

# Test each resume
for resume_file in resume_files:
    print(f"\n{'='*70}")
    print(f"TESTING: {resume_file.name}")
    print(f"{'='*70}")
    
    test_result = {
        "file": resume_file.name,
        "file_size_kb": resume_file.stat().st_size / 1024,
        "parsing": {},
        "ats_scoring": {},
        "llm_optimization": {},
        "format_validation": {},
        "warnings": [],
    }
    
    try:
        # PHASE 1: PARSING
        print("\n[1/4] PARSING PHASE...")
        with resume_file.open("rb") as fh:
            parse_resp = client.post("/api/v1/parse/resume", files={"resume_file": (resume_file.name, fh, "application/pdf")})
        
        if parse_resp.status_code != 200:
            test_result["warnings"].append(f"Parse failed: {parse_resp.status_code}")
            print(f"  ERROR: Parse returned {parse_resp.status_code}")
            results[resume_file.name] = test_result
            continue
        
        parse_json = parse_resp.json()
        resume_analysis = parse_json.get("resume_analysis", {})
        entities = resume_analysis.get("entities", {})
        
        # Validate parsing
        contact, contact_checks = validate_contact(entities)
        found_sections, missing_sections = validate_sections(entities)
        exp_count, exp_quality = validate_experience_entries(entities)
        skill_count, top_skills = validate_skills(entities)
        edu_count, edu_quality = validate_education(entities)
        
        test_result["parsing"] = {
            "status": "success",
            "contact": contact_checks,
            "sections_found": found_sections,
            "sections_missing": missing_sections,
            "experience": {
                "count": exp_count,
                "quality": exp_quality,
            },
            "skills": {
                "count": skill_count,
                "sample": top_skills,
            },
            "education": {
                "count": edu_count,
                "quality": edu_quality,
            },
        }
        
        print(f"  [OK] Contact: {contact_checks}")
        print(f"  [OK] Sections found: {found_sections}")
        if missing_sections:
            print(f"  [WARN] Sections missing: {missing_sections}")
            test_result["warnings"].append(f"Missing sections: {missing_sections}")
        print(f"  [OK] Experiences: {exp_count} entries")
        print(f"  [OK] Skills: {skill_count} total")
        print(f"  [OK] Education: {edu_count} entries")
        
        # PHASE 2: ATS SCORING
        print("\n[2/4] ATS SCORING PHASE...")
        with resume_file.open("rb") as fh:
            ats_resp = client.post("/api/ats/analyze", files={"resume_file": (resume_file.name, fh, "application/pdf")})
        
        if ats_resp.status_code == 200:
            ats_json = ats_resp.json()
            ats_score = ats_json.get("ats_score")
            test_result["ats_scoring"] = {
                "status": "success",
                "ats_score": ats_score,
                "missing_keywords": ats_json.get("missing_keywords", [])[:5],
            }
            print(f"  [OK] ATS Score: {ats_score}")
        else:
            test_result["ats_scoring"]["status"] = "failed"
            print(f"  [ERROR] ATS failed with {ats_resp.status_code}")
        
        # PHASE 3: LLM OPTIMIZATION
        print("\n[3/4] LLM OPTIMIZATION PHASE...")
        with resume_file.open("rb") as fh:
            fix_resp = client.post("/api/v1/analyze/ats/fix", files={"resume_file": (resume_file.name, fh, "application/pdf")})
        
        if fix_resp.status_code != 200:
            test_result["llm_optimization"]["status"] = "failed"
            test_result["warnings"].append(f"LLM optimization failed: {fix_resp.status_code}")
            print(f"  [ERROR] Fix failed with {fix_resp.status_code}")
            results[resume_file.name] = test_result
            continue
        
        fix_json = fix_resp.json()
        optimized_text = fix_json.get("optimized_text", "")
        
        test_result["llm_optimization"] = {
            "status": "success",
            "before_score": fix_json.get("before_score"),
            "after_score": fix_json.get("after_score"),
            "score_improvement": (fix_json.get("after_score", 0) - fix_json.get("before_score", 0)) if fix_json.get("after_score") and fix_json.get("before_score") else 0,
            "output_length": len(optimized_text),
            "output_lines": len(optimized_text.splitlines()),
        }
        
        print(f"  [OK] Scores: {fix_json.get('before_score')} -> {fix_json.get('after_score')} (improvement: {test_result['llm_optimization']['score_improvement']})")
        print(f"  [OK] Output length: {len(optimized_text)} chars, {len(optimized_text.splitlines())} lines")
        
        # PHASE 4: FORMAT VALIDATION
        print("\n[4/4] FORMAT VALIDATION PHASE...")
        format_checks = validate_output_format(optimized_text)
        test_result["format_validation"] = {
            "has_name_line": format_checks["has_name_line"],
            "has_sections": format_checks["has_sections"],
            "proper_bullets": format_checks["proper_bullets"],
            "sections_in_output": list(format_checks["structure"].keys()),
        }
        
        opt_text_lines = optimized_text.splitlines()
        first_line = opt_text_lines[0].strip() if opt_text_lines else ""
        
        print(f"  [OK] Has name line: {format_checks['has_name_line']} ('{first_line}')")
        print(f"  [OK] Has sections: {format_checks['has_sections']}")
        print(f"  [OK] Has bullets: {format_checks['proper_bullets']}")
        print(f"  [OK] Sections found: {list(format_checks['structure'].keys())}")
        
        # Verify content preservation
        parsed_name = (contact or {}).get("name", "").lower()
        if parsed_name and parsed_name not in first_line.lower() and first_line.lower() != "candidate":
            test_result["warnings"].append(f"Name mismatch: parsed '{parsed_name}' but output starts with '{first_line}'")
        
        # Check that skills section exists if we had skills
        if skill_count > 0 and "skills" not in format_checks["structure"]:
            test_result["warnings"].append(f"Skills section missing from output (had {skill_count} in parsed)")
        
        # Check that experience section exists if we had experience
        if exp_count > 0 and "experience" not in format_checks["structure"]:
            test_result["warnings"].append(f"Experience section missing from output (had {exp_count} in parsed)")
        
    except Exception as e:
        test_result["status_code"] = 500
        test_result["error"] = str(e)
        print(f"  [EXCEPTION] {e}")
    
    results[resume_file.name] = test_result
    
    # Print summary
    if test_result.get("warnings"):
        print(f"\nWARNINGS ({len(test_result['warnings'])}):")
        for w in test_result["warnings"]:
            print(f"   - {w}")
    else:
        print(f"\nALL CHECKS PASSED")

# Save comprehensive report
report_path = Path("samples") / "comprehensive_validation_report.json"
report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

# Print summary table
print(f"\n{'='*70}")
print("COMPREHENSIVE VALIDATION SUMMARY")
print(f"{'='*70}\n")

summary = {
    "total_files": len(resume_files),
    "fully_passed": 0,
    "with_warnings": 0,
    "failed": 0,
}

for fname, result in results.items():
    status = "[PASS]"
    if result.get("error"):
        status = "[FAIL]"
        summary["failed"] += 1
    elif result.get("warnings"):
        status = f"[WARN-{len(result['warnings'])}]"
        summary["with_warnings"] += 1
    else:
        summary["fully_passed"] += 1
    
    print(f"{status:15} {fname}")

print(f"\n{'='*70}")
print(f"Total: {summary['fully_passed']} passed, {summary['with_warnings']} with warnings, {summary['failed']} failed")
print(f"Report saved to: {report_path}\n")
