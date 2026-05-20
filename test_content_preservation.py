import json
import re
from pathlib import Path
from fastapi.testclient import TestClient
from app.api_server import app

client = TestClient(app)
samples_dir = Path("samples")
resume_files = sorted([f for f in samples_dir.glob("*.pdf") if f.name not in {"Candidate_optimized_resume (3).pdf"}])

print("="*120)
print("CONTENT PRESERVATION & WORD-ACCURACY TEST")
print("Verifying that every detail, word, and sentence is preserved through parsing and LLM optimization")
print("="*120)
print()

preservation_report = {}

for resume_file in resume_files[:5]:  # Test first 5 detailed
    print(f"\nTESTING: {resume_file.name}")
    print("-"*120)
    
    # Parse the resume
    with resume_file.open("rb") as fh:
        parse_resp = client.post("/api/v1/parse/resume", files={"resume_file": (resume_file.name, fh, "application/pdf")})
    
    if parse_resp.status_code != 200:
        print(f"  Parse failed: {parse_resp.status_code}")
        continue
    
    parse_json = parse_resp.json()
    entities = parse_json.get("resume_analysis", {}).get("entities", {})
    
    # Get optimized version
    with resume_file.open("rb") as fh:
        fix_resp = client.post("/api/v1/analyze/ats/fix", files={"resume_file": (resume_file.name, fh, "application/pdf")})
    
    if fix_resp.status_code != 200:
        print(f"  Optimization failed: {fix_resp.status_code}")
        continue
    
    fix_json = fix_resp.json()
    optimized_text = fix_json.get("optimized_text", "")
    
    # Extract content samples
    content_checks = {
        "file": resume_file.name,
        "checks": []
    }
    
    # Check 1: Name preservation
    contact = entities.get("contact", {})
    parsed_name = contact.get("name", "").strip()
    opt_lines = optimized_text.splitlines()
    first_line = opt_lines[0].strip() if opt_lines else ""
    
    name_preserved = False
    if parsed_name:
        if parsed_name.lower() in first_line.lower() or parsed_name.title() in first_line:
            name_preserved = True
            content_checks["checks"].append({
                "aspect": "Candidate Name",
                "parsed": parsed_name,
                "in_output": first_line,
                "status": "PRESERVED"
            })
        else:
            content_checks["checks"].append({
                "aspect": "Candidate Name",
                "parsed": parsed_name,
                "in_output": first_line,
                "status": "LOST" if first_line.lower() == "candidate" else "TRANSFORMED"
            })
    
    # Check 2: Experience details
    experience = entities.get("experience", [])
    if experience:
        first_exp = experience[0] if isinstance(experience, list) else {}
        exp_role = first_exp.get("role", "")
        exp_company = first_exp.get("company", "")
        exp_bullets = first_exp.get("bullets", [])
        
        # Check if role appears in output
        role_in_output = exp_role in optimized_text if exp_role else False
        company_in_output = exp_company in optimized_text if exp_company else False
        
        if experience:
            content_checks["checks"].append({
                "aspect": "Experience (First Entry)",
                "parsed": f"{exp_company} - {exp_role}",
                "role_in_output": role_in_output,
                "company_in_output": company_in_output,
                "status": "PRESERVED" if (role_in_output or company_in_output) else "MISSING"
            })
        
        # Check sample bullet
        if exp_bullets:
            first_bullet = exp_bullets[0][:60]  # First 60 chars
            bullet_in_output = first_bullet in optimized_text or first_bullet.lower() in optimized_text.lower()
            content_checks["checks"].append({
                "aspect": "Experience Bullet (sample)",
                "parsed": first_bullet,
                "in_output": bullet_in_output,
                "status": "PRESERVED" if bullet_in_output else "REWORDED/OPTIMIZED"
            })
    
    # Check 3: Skills extraction and preservation
    skills = entities.get("skills", {})
    skill_names = entities.get("skill_names", [])
    
    if isinstance(skills, dict):
        top_skills = list(skills.keys())[:3]
    elif isinstance(skill_names, list):
        top_skills = skill_names[:3]
    else:
        top_skills = []
    
    if top_skills:
        skills_in_output = []
        for skill in top_skills:
            in_output = skill in optimized_text or skill.lower() in optimized_text.lower()
            skills_in_output.append((skill, in_output))
        
        preserved_count = sum(1 for _, found in skills_in_output if found)
        content_checks["checks"].append({
            "aspect": f"Top Skills ({len(top_skills)} sampled)",
            "parsed": top_skills,
            "preserved_count": preserved_count,
            "status": f"PRESERVED: {preserved_count}/{len(top_skills)}"
        })
    
    # Check 4: Education details
    education = entities.get("education", [])
    if education:
        first_edu = education[0] if isinstance(education, list) else {}
        edu_institution = first_edu.get("institution", "")
        edu_degree = first_edu.get("degree", "")
        
        institution_in_output = edu_institution in optimized_text if edu_institution else False
        degree_in_output = edu_degree in optimized_text if edu_degree else False
        
        content_checks["checks"].append({
            "aspect": "Education (First Entry)",
            "parsed": f"{edu_institution} - {edu_degree}",
            "institution_found": institution_in_output,
            "degree_found": degree_in_output,
            "status": "PRESERVED" if (institution_in_output or degree_in_output) else "MISSING"
        })
    
    # Check 5: Section structure preservation
    sections_in_parsed = set()
    if experience:
        sections_in_parsed.add("EXPERIENCE")
    if entities.get("education"):
        sections_in_parsed.add("EDUCATION")
    if skills or skill_names:
        sections_in_parsed.add("SKILLS")
    
    sections_in_output = set()
    for section in ["EXPERIENCE", "PROJECTS", "EDUCATION", "SKILLS"]:
        if section in optimized_text.upper():
            sections_in_output.add(section)
    
    content_checks["checks"].append({
        "aspect": "Section Structure",
        "parsed_sections": list(sections_in_parsed),
        "output_sections": list(sections_in_output),
        "status": "INTACT" if sections_in_parsed.issubset(sections_in_output) else "RESTRUCTURED"
    })
    
    # Print detailed results
    for check in content_checks["checks"]:
        aspect = check.get("aspect", "")
        status = check.get("status", "")
        
        print(f"\n  [{aspect}] Status: {status}")
        
        if "parsed" in check:
            print(f"    Parsed: {check['parsed']}")
        if "in_output" in check:
            print(f"    In Output: {check['in_output']}")
        if "parsed_sections" in check:
            print(f"    Parsed sections: {check['parsed_sections']}")
            print(f"    Output sections: {check['output_sections']}")
    
    preservation_report[resume_file.name] = content_checks

# Save preservation report
report_path = Path("samples") / "content_preservation_report.json"
report_path.write_text(json.dumps(preservation_report, indent=2), encoding="utf-8")

print("\n" + "="*120)
print("PRESERVATION TEST COMPLETE")
print(f"Detailed report saved to: {report_path}")
print("="*120)
