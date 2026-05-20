import json
from pathlib import Path

report = json.loads(Path('samples/comprehensive_validation_report.json').read_text())

print('='*100)
print('DETAILED QUALITY ASSURANCE REPORT - PARSING & STRUCTURE VALIDATION')
print('='*100)
print()

for i, (fname, data) in enumerate(report.items(), 1):
    print(f'{i}. {fname}')
    print('-' * 100)
    
    # PARSING SECTION
    parsing = data.get('parsing', {})
    if parsing.get('status') == 'success':
        contact = parsing.get('contact', {})
        exp = parsing.get('experience', {})
        skills = parsing.get('skills', {})
        edu = parsing.get('education', {})
        missing = parsing.get('sections_missing', [])
        
        print(f'   PARSING: Contact extracted: {contact}')
        print(f'            Experience entries: {exp.get("count", 0)}')
        print(f'            Skills extracted: {skills.get("count", 0)}')
        print(f'            Education entries: {edu.get("count", 0)}')
        if missing:
            print(f'            WARNING: Missing sections: {missing}')
    else:
        print(f'   PARSING: FAILED')
    
    # ATS SCORING
    ats = data.get('ats_scoring', {})
    if ats.get('status') == 'success':
        score = ats.get('ats_score', '?')
        print(f'   ATS SCORING: Initial ATS score = {score}')
    
    # LLM OPTIMIZATION
    llm = data.get('llm_optimization', {})
    if llm.get('status') == 'success':
        before = llm.get('before_score', '?')
        after = llm.get('after_score', '?')
        improvement = llm.get('score_improvement', 0)
        output_lines = llm.get('output_lines', 0)
        print(f'   LLM OPTIMIZATION: Score improved {before} -> {after} (delta: {improvement:+.0f})')
        print(f'                     Output: {output_lines} lines generated')
    
    # FORMAT VALIDATION
    fmt = data.get('format_validation', {})
    has_name = fmt.get('has_name_line', False)
    has_sections = fmt.get('has_sections', False)
    has_bullets = fmt.get('proper_bullets', False)
    sections = fmt.get('sections_in_output', [])
    print(f'   FORMAT VALIDATION: Name present: {has_name}')
    print(f'                      Sections present: {has_sections}')
    print(f'                      Bullets formatted: {has_bullets}')
    print(f'                      Output sections: {", ".join(sections)}')
    
    # WARNINGS
    warnings = data.get('warnings', [])
    if warnings:
        print(f'   ISSUES FOUND:')
        for w in warnings:
            print(f'            - {w}')
    else:
        print(f'   VERDICT: ALL QUALITY CHECKS PASSED')
    
    print()

print('='*100)
print('SUMMARY STATISTICS')
print('='*100)

fully_passed = sum(1 for d in report.values() if not d.get('warnings'))
with_warnings = len(report) - fully_passed
failed = sum(1 for d in report.values() if d.get('error'))

print(f'\nTotal resumes tested: {len(report)}')
print(f'  - Fully passed: {fully_passed}')
print(f'  - With warnings: {with_warnings}')
print(f'  - Failed: {failed}')
print()

# Calculate average improvements
total_improvement = 0
count = 0
for data in report.values():
    improvement = data.get('llm_optimization', {}).get('score_improvement', 0)
    if improvement:
        total_improvement += improvement
        count += 1

if count > 0:
    avg_improvement = total_improvement / count
    print(f'Average ATS score improvement: {avg_improvement:.1f} points')
else:
    print('No LLM optimizations completed')

print()
print('='*100)
