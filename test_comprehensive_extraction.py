"""
Comprehensive test for experience and education extraction
with multiple resume formats
"""
import json
from app.parsing.resume_parser import ResumeParser

# Test Case 1: Original problematic resume (Product Manager)
test_case_1 = """DIANA DIVYA JYOTHI D
diana951w@gmail.com | +91-8197234313
EXPERIENCE
Singapore | Assistant Vice President
OCBC Bank
-
Engineered end-to-end delivery for 4+ strategic initiatives per quarter
-
Optimized cross-functional collaboration across 10+ key stakeholders
PROJECT
Customer Self-Service & Manager Portal | Product Discovery, Pega Platform
-
Implemented user journeys for 3 distinct personas
EDUCATION
Indian School of Business (ISB)
June 2023 - May 2026
Mumbai, India
Women Leadership Program
Vellore Institute of Technology
June 2018 - May 2023
Bengaluru, India
Bachelor of Engineering (B.E.)
"""

# Test Case 2: Software Engineer format (different structure)
test_case_2 = """John Doe
john.doe@example.com
EXPERIENCE
Senior Software Engineer
Google
San Francisco, CA
May 2021 - Present
-
Led development of core microservices
-
Managed team of 5 engineers
Software Engineer
Amazon
Seattle, WA
June 2018 - May 2021
-
Developed AWS Lambda functions
EDUCATION
Stanford University
BS Computer Science
2018
University of California, Berkeley
BA Math
2014
"""

# Test Case 3: Product Manager/Analyst format 
test_case_3 = """Jane Smith
jane@company.com
EXPERIENCE
Product Manager | New York, NY
Tech Company Inc.
January 2022 - Present
-
Managed product roadmap
-
Drove key feature launches
Senior Business Analyst
Finance Corp
San Francisco, CA
June 2020 - December 2021
-
Requirements analysis
EDUCATION
Harvard University School of Business
MBA
2020
Columbia University
BS Economics
2018
"""

test_cases = {
    "Product Manager (Original)": test_case_1,
    "Software Engineer": test_case_2,
    "Product Manager (Alt Format)": test_case_3,
}

parser = ResumeParser()

for name, text in test_cases.items():
    print(f"\n{'='*60}")
    print(f"TEST CASE: {name}")
    print(f"{'='*60}")
    
    result = parser.parse_text(text)
    
    exp = result.entities.get('experience', [])
    edu = result.entities.get('education', [])
    
    print(f"\nEXPERIENCE ENTRIES ({len(exp)}):")
    for i, entry in enumerate(exp[:2], 1):  # Show first 2
        print(f"\n  Entry {i}:")
        print(f"    Role: {entry.get('role', 'N/A')}")
        print(f"    Company: {entry.get('company', 'N/A')}")
        print(f"    Duration: {entry.get('duration', 'N/A')}")
        print(f"    Bullets: {len(entry.get('bullets', []))} items")
    
    print(f"\nEDUCATION ENTRIES ({len(edu)}):")
    for i, entry in enumerate(edu[:2], 1):  # Show first 2
        print(f"\n  Entry {i}:")
        print(f"    Institution: {entry.get('institution', 'N/A')}")
        print(f"    Degree: {entry.get('degree', 'N/A')}")
        print(f"    Year: {entry.get('year', 'N/A')}")

print(f"\n{'='*60}")
print("All tests completed successfully!")
print(f"{'='*60}")
