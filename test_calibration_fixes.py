#!/usr/bin/env python
"""Diagnostic to show the impact of three calibration fixes."""

from pathlib import Path
from app.parsing.resume_parser import ResumeParser
from app.parsing.jd_parser import parse_job_description
from app.intelligence.skill_alignment import align_skills
from app.intelligence.experience_alignment import align_experience
from app.intelligence.ats_engine import compute_ats_score
from app.intelligence.utils import flatten_experience_bullets

# Load sample resume (junior dev) and JD
with open('samples/resume_junior_web_developer.txt') as f:
    resume_text = f.read()
with open('samples/jd_fullstack_developer.txt') as f:
    jd_text = f.read()

# Parse resume
parser = ResumeParser()
temp_path = Path('samples/resume_junior_web_developer.txt')
resume_result = parser.parse_file(temp_path, jd_context={"text": jd_text})
resume_output = resume_result.to_dict()

# Parse JD
jd_result = parse_job_description(jd_text)

# Extract entities
resume_entities = resume_output.get("entities", {})
resume_metadata = resume_output.get("metadata", {})
resume_sections = resume_output.get("sections", {})

jd_skills_required = jd_result.get("skills_required", [])
jd_skills_optional = jd_result.get("skills_optional", [])
jd_responsibilities = jd_result.get("responsibilities", [])
jd_importance = jd_result.get("importance_weights", {})

resume_skills = resume_entities.get("skills", [])
resume_experience = resume_entities.get("experience", [])

# Get bullets
resume_bullets = flatten_experience_bullets(resume_experience)

# Alignment analysis
skill_alignment = align_skills(
    resume_skills=resume_skills,
    jd_skills=sorted(set(jd_skills_required) | set(jd_skills_optional)),
    experience_bullets=resume_bullets
)

experience_alignment = align_experience(
    jd_responsibilities=jd_responsibilities,
    jd_importance=jd_importance,
    resume_experience=resume_experience,
    resume_bullets=resume_bullets,
)

# Compute ATS
result = compute_ats_score(
    skill_alignment=skill_alignment,
    experience_alignment=experience_alignment,
    resume_entities=resume_entities,
    resume_metadata=resume_metadata,
    jd_context=jd_result,
    resume_sections=resume_sections,
    resume_text=resume_text
)

print('\n=== CALIBRATION FIX RESULTS (Junior Dev) ===\n')
print(f"[OK] Skill Score (0.12 penalty + 0.6x for <2yr): {result['components']['skill_score']:.3f}")
print(f"     (years-aware penalty reduction applied)\n")
print(f"[OK] Experience Score (0.65 partial weight + 0.05 bonus): {result['components']['experience_score']:.3f}")
print(f"     (ResumeWorded-style: partial work is valued)\n")
print(f"[OK] Impact Score (+0.1 complexity boost): {result['components']['impact_score']:.3f}")
print(f"     (rewards technical language: pipeline, ML, etc.)\n")
print(f"[SCORE] Final ATS: {result['ats_score']:.3f}\n")

print('Skill Breakdown:')
matched = skill_alignment.get('matched', [])
weak = skill_alignment.get('weak', [])
missing = skill_alignment.get('missing', [])
print(f"  - Matched: {len(matched)}")
print(f"  - Weak: {len(weak)}")
if missing:
    missing_names = ', '.join(str(m.get('jd_skill', 'unknown')) for m in missing[:3])
    print(f"  - Missing ({len(missing)}): {missing_names}")
print()

print('Experience Coverage:')
covered = experience_alignment.get('covered', [])
partial = experience_alignment.get('partial', [])
print(f"  - Fully Covered: {len(covered)}")
print(f"  - Partially Covered: {len(partial)}")
print()

print('Impact Signals:')
if resume_bullets:
    print(f"  - Bullets Found: {len(resume_bullets)}")
    for i, bullet in enumerate(resume_bullets[:3], 1):
        preview = bullet[:70] + "..." if len(bullet) > 70 else bullet
        print(f"      {i}. {preview}")
