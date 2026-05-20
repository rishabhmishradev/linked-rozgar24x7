import sys
import json
import warnings
import os

# Suppress warnings and info messages
warnings.filterwarnings("ignore")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

from app.parsing.resume_parser import ResumeParser

raw_text = """DIANA DIVYA JYOTHI D
diana951w@gmail.com | +91-8197234313
EXPERIENCE
Singapore | Assistant Vice President
OCBC Bank
-
Engineered end-to-end delivery for 4+ strategic initiatives per quarter, ensuring 100% alignment with
operational and regulatory compliance mandates for Assistant Vice President at Singapore
-
Optimized cross-functional collaboration across 10+ key stakeholders, reducing requirement ambiguity and
closing documentation gaps within a 48-hour turnaround window for Assistant Vice President at Singapore
-
Streamlined led discovery workshops with Business Analysts and Scrum Masters to define KPIs and success
metrics for 6+ major product releases for Assistant Vice President at Singapore
-
Implemented product backlogs in partnership with Product Owners, consistently delivering 20+ user stories
per sprint with a 95% sprint goal achievement rate for Assistant Vice President at Singapore
PROJECTS
Customer Self-Service & Manager Portal | Product Discovery, Pega Platform February 25 - April 25
-
Implemented user journeys for 3 distinct personas and deployed 8 core portal features, resulting in an 18%
increase in overall task completion rates for Customer Self-Service & Manager Portal
-
Delivered navigation and complex form logic across 20+ screens, successfully reducing average handling time
for end-users by 12% for Customer Self-Service & Manager Portal
-
Engineered role-based dashboards and automated approval workflows, decreasing internal follow-up requests
by 25% and accelerating processing speed for Customer Self-Service & Manager Portal
EDUCATION
Indian School of Business (ISB)
June 2023 - May 2026
Mumbai, India
Women Leadership Program
Vellore Institute of Technology
June 2018 - May 2023
Bengaluru, India
Bachelor of Engineering (B.E.)
SKILLS
Tools: Product Discovery, PRD/BRD, Roadmaps, OKRs, Feature Prioritization (RICE/MoSCoW), Product
Backlog, User Stories., KPI Design, Funnel Analysis, Cohort/Retention Analysis, SQL, Power BI, Excel.,
Agile/Scrum, Sprint Planning, Stakeholder Management, Risk Management, UAT/SIT, Go-Live Readiness,
Hypercare., Jira, Confluence, Azure DevOps, Git, Jenkins, ServiceNow, Pega Platform., Digital Banking,
Compliance Workflows (FATCA/CIP/Doc), Workflow Automation, Enterprise Platforms.
Data Visualization: Dashboarding (Power BI/Excel)., Power BI, Excel.
OTHER
Certifications
- PMP Certified | CERTIFICATE
-"""

parser = ResumeParser()
result = parser.parse_text(raw_text)

exp = result.entities['experience']
edu = result.entities['education']

print('=== EXPERIENCE PARSING RESULT ===')
print(json.dumps(exp, indent=2))

print('\n=== EDUCATION PARSING RESULT ===')
print(json.dumps(edu, indent=2))
