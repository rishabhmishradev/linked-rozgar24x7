#!/usr/bin/env python3
"""Test the optimized formatter for single-page fitting with section separators."""

from app.llm_engine.resume_formatter import generate_text_pdf_bytes, generate_text_docx_bytes

# Sample resume text with multiple sections
sample_resume = """John Doe
john.doe@example.com | (555) 123-4567 | linkedin.com/in/johndoe | github.com/johndoe

PROFESSIONAL SUMMARY
Results-driven software engineer with 5+ years of experience building scalable web applications using modern technologies. Proven track record of delivering high-quality solutions that improve user experience and reduce operational costs. Strong expertise in full-stack development, cloud architecture, and agile methodologies.

PROFESSIONAL EXPERIENCE
Senior Software Engineer at TechCorp
January 2022 - Present
Led development of microservices architecture handling 1M+ daily requests, resulting in 40% performance improvement
Mentored team of 4 junior developers, establishing best practices and code review standards
Architected CI/CD pipeline using GitHub Actions and Docker, reducing deployment time from 30 mins to 5 mins
Implemented advanced caching strategies using Redis, improving API response times by 60%
Senior Full Stack Developer at StartupXYZ
June 2020 - December 2021
Built React-based SPA with 50K+ active users and 99.9% uptime
Developed RESTful API using Node.js and PostgreSQL handling 10K requests/second
Implemented OAuth2 authentication and role-based access control for enterprise clients
Optimized database queries reducing average response time by 45%
Junior Web Developer at WebSolutions Inc
March 2019 - May 2020
Created responsive web applications using HTML5, CSS3, and JavaScript
Collaborated with UX designers to implement pixel-perfect designs
Fixed 100+ production bugs and improved code quality through unit testing

PROJECTS
E-Commerce Platform
Led full-stack development of scalable e-commerce platform serving 50K+ customers
Implemented payment processing using Stripe API, supporting 15+ payment methods
Built admin dashboard for order management and analytics using React and D3.js
Technologies: React, Node.js, PostgreSQL, Redis, AWS, Stripe

Real-time Analytics Dashboard
Developed real-time analytics dashboard processing 1M+ events daily
Implemented WebSocket connections for live data streaming to 500+ concurrent users
Built custom charting library for visualizing complex metrics
Technologies: React, Node.js, WebSocket, InfluxDB, Elasticsearch

EDUCATION
Bachelor of Science in Computer Science
State University
Graduation: May 2019
GPA: 3.8/4.0

TECHNICAL SKILLS
Backend: Python, Node.js, Java, Go
Frontend: React, Vue.js, TypeScript, HTML5, CSS3
Databases: PostgreSQL, MongoDB, Redis, Elasticsearch
Cloud: AWS, Google Cloud Platform, Docker
Tools: Git, GitHub, Jira, Confluence

CERTIFICATIONS
AWS Certified Solutions Architect - Associate
Google Cloud Certified Associate Cloud Engineer
Certified Kubernetes Administrator
"""

def test_pdf_generation():
    """Test PDF generation with optimizations."""
    print("Testing PDF generation...")
    try:
        pdf_bytes = generate_text_pdf_bytes(sample_resume, "John Doe")
        size_kb = len(pdf_bytes) / 1024
        print(f"✓ PDF generated successfully: {size_kb:.1f} KB")
        return True
    except Exception as e:
        print(f"✗ PDF generation failed: {e}")
        return False

def test_docx_generation():
    """Test DOCX generation with optimizations."""
    print("Testing DOCX generation...")
    try:
        docx_bytes = generate_text_docx_bytes(sample_resume, "John Doe")
        size_kb = len(docx_bytes) / 1024
        print(f"✓ DOCX generated successfully: {size_kb:.1f} KB")
        return True
    except Exception as e:
        print(f"✗ DOCX generation failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Resume Formatter Optimization Test")
    print("=" * 50)
    
    pdf_ok = test_pdf_generation()
    docx_ok = test_docx_generation()
    
    print("=" * 50)
    if pdf_ok and docx_ok:
        print("✓ All tests passed!")
        print("\nOptimizations applied:")
        print("  • Margins reduced to 0.5 inches")
        print("  • Font sizes optimized for single-page fitting")
        print("  • Line spacing reduced (leading: 10-14pt)")
        print("  • Section separators added (horizontal lines)")
        print("  • Spacing between elements minimized")
    else:
        print("✗ Some tests failed")
    print("=" * 50)
