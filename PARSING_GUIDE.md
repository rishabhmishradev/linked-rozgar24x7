# Resume Parser - User Guide

Welcome to the Resume Parser! This guide will help you get started with parsing resumes and job descriptions.

## 📚 Table of Contents

1. [Quick Start](#quick-start)
2. [For Non-Technical Users](#for-non-technical-users)
3. [For Technical Users](#for-technical-users)
4. [Testing Guide](#testing-guide)
5. [Troubleshooting](#troubleshooting)
6. [Output Format](#output-format)

---

## 🚀 Quick Start

### Installation

1. **Clone or download the project**
   ```bash
   cd resume_builder_project
   ```

2. **Install Python dependencies** (requires Python 3.10+)
   ```bash
   pip install -r requirements.txt
   ```

3. **Download required ML models** (one-time setup)
   ```bash
   python -c "import spacy; spacy.load('en_core_web_sm')" 2>/dev/null || python -m spacy download en_core_web_sm
   ```

---

## 👤 For Non-Technical Users

### Using the Web Interface (Easiest!)

The web interface is the simplest way to use the parser. **No command line required!**

#### Step 1: Start the Web App
```bash
streamlit run app/web_app.py
```

A browser window will automatically open with the parser interface.

#### Step 2: Choose Your Task

**Option A: Parse a Resume**
1. Click "Parse Resume" button
2. Upload your resume (PDF, DOCX, or TXT)
3. View the results with beautiful formatting
4. Download results as JSON if you need raw data

**Option B: Parse a Job Description**
1. Click "Parse Job Description"
2. Either upload a text file or paste the job description
3. View extracted skills, responsibilities, and seniority level
4. Download results as JSON

**Option C: Compare Resume & Job Description**
1. Click "Compare Resume & JD"
2. Upload your resume and job description
3. See:
   - How many required skills you have
   - Which skills are missing
   - Your overall match percentage

#### What the Results Show You

**Resume Results:**
- 📧 Contact information (name, email, phone, LinkedIn)
- 💼 Experience entries (roles, companies, duration, achievements)
- 🎯 Skills with confidence scores (higher = more confident)
- 🎓 Education details
- 📊 Overall completeness and parsing confidence

**Job Description Results:**
- 🔴 Required skills (must-haves for the job)
- 🟡 Optional skills (nice-to-haves)
- ✅ Key responsibilities
- 📊 Seniority level

**Comparison Results:**
- ✅ Matched Required Skills (you have these)
- ⚠️ Missing Required Skills (you don't have)
- 🟡 Matched Optional Skills (bonus)

---

## 🖥️ For Technical Users

### Using the Command Line Interface

The CLI provides powerful parsing capabilities with full control and customization.

#### Basic Resume Parsing

**Show summary of a resume:**
```bash
python -m app.cli parse resume.pdf --format summary
```

**Get full JSON output:**
```bash
python -m app.cli parse resume.pdf --format json
```

**Save output to file:**
```bash
python -m app.cli parse resume.pdf --output result.json
```

**Parse with job description context:**
```bash
python -m app.cli parse resume.pdf --jd job_description.txt --format summary
```

#### Job Description Parsing

**Parse a job description:**
```bash
python -m app.cli parse-jd job_description.txt --format summary
```

**Get JSON output:**
```bash
python -m app.cli parse-jd job_description.txt --format json --output jd_parsed.json
```

#### Programmatic Usage

Use the parser in your Python code:

```python
from app.parsing.resume_parser import ResumeParser
from app.parsing.jd_parser import parse_job_description

# Parse a resume
parser = ResumeParser()
result = parser.parse_file("resume.pdf")

# Access the results
print(f"Contact: {result.entities['contact']}")
print(f"Skills: {result.entities['skills']}")
print(f"Experience: {result.entities['experience']}")
print(f"Completeness Score: {result.metadata['completeness_score']}")

# Parse a job description
with open("job_description.txt") as f:
    jd_text = f.read()

jd_result = parse_job_description(jd_text)
print(f"Required Skills: {jd_result['skills_required']}")
print(f"Seniority: {jd_result['seniority']}")

# Parse resume with JD context for better matching
result = parser.parse_file("resume.pdf", jd_context={"text": jd_text})
```

---

## 🧪 Testing Guide

### Run Automated Tests

We provide an easy test suite that validates the parser on sample resumes and job descriptions.

#### For Non-Technical Users:

Open a command prompt in the project folder and run:
```bash
python run_tests.py
```

This will:
1. Parse 3 sample resumes (junior, mid-level, and senior)
2. Parse 2 sample job descriptions
3. Compare resumes with job descriptions
4. Show you a pass/fail report

**What to expect:**
```
======================================================================
RESUME PARSER - COMPREHENSIVE TEST SUITE
======================================================================

✅ PASS: All tests passed! System is ready for production use.
```

#### For Technical Users:

**Run tests with pytest:**
```bash
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html  # Generate coverage report
```

**Test specific modules:**
```bash
pytest tests/parsing/test_resume_parser.py -v
pytest tests/parsing/test_section_detector.py -v
```

### Test What's Included

The test suite validates:

✅ **Text Extraction**
- PDF parsing accuracy
- Multi-format support (DOCX, TXT, RTF)

✅ **Section Detection**
- Correct identification of resume sections
- Confidence scoring accuracy

✅ **Entity Extraction**
- Contact information extraction
- Skills identification and scoring
- Experience entry parsing
- Education parsing

✅ **Skill Scoring**
- Confidence calculation
- Adaptive weighting by experience level
- Negative penalty detection

✅ **JD Parsing**
- Skill extraction from job descriptions
- Responsibility identification
- Seniority level detection

✅ **Resume-JD Matching**
- Skill matching accuracy
- Gap analysis

---

## 📁 Sample Files

Located in the `samples/` directory:

**Resumes:**
- `resume_senior_ml_engineer.txt` - 7+ years ML experience
- `resume_mid_level_engineer.txt` - 4 years full-stack experience
- `resume_junior_web_developer.txt` - Fresh graduate, bootcamp

**Job Descriptions:**
- `jd_senior_ml_engineer.txt` - Senior ML role
- `jd_fullstack_developer.txt` - Junior/mid-level web dev role

Use these to test the parser or as examples for formatting your own resume.

---

## 📊 Output Format

### Resume Output Structure

```json
{
  "raw_text": "Full resume text...",
  "sections": {
    "experience": "Experience section text...",
    "skills": "Skills section text...",
    "education": "Education section text..."
  },
  "entities": {
    "contact": {
      "name": "John Smith",
      "email": "john@example.com",
      "phone": "(555) 123-4567",
      "linkedin": "linkedin.com/in/johnsmith"
    },
    "experience": [
      {
        "role": "Senior ML Engineer",
        "company": "TechCorp",
        "duration": "3 years",
        "start_date": "2021-01",
        "end_date": null,
        "bullets": ["Deployed CNN model...", "Led ML team..."],
        "skills_inferred": ["PyTorch", "TensorFlow"]
      }
    ],
    "skills": [
      {
        "name": "Python",
        "confidence": 0.95,
        "frequency": 5,
        "score": 0.92,
        "source": ["experience", "summary"],
        "penalty": 0.0,
        "penalty_reasons": []
      }
    ],
    "education": [
      {
        "degree": "M.S.",
        "field": "Machine Learning",
        "school": "Carnegie Mellon University",
        "year": "2015"
      }
    ]
  },
  "metadata": {
    "completeness_score": 0.85,
    "parsing_confidence": 0.92,
    "section_confidence": 0.88,
    "warnings": ["No LinkedIn found"]
  }
}
```

### Job Description Output Structure

```json
{
  "skills_required": ["Python", "Deep Learning", "PyTorch"],
  "skills_optional": ["AWS", "Kubernetes"],
  "responsibilities": [
    "Design and deploy ML models",
    "Optimize model performance"
  ],
  "tools": ["PyTorch", "TensorFlow"],
  "seniority": "senior",
  "importance": {
    "Python": 0.95,
    "Deep Learning": 0.88
  }
}
```

---

## ❓ Troubleshooting

### "Module not found" error

**Problem:** `ModuleNotFoundError: No module named 'app'`

**Solution:**
```bash
# Make sure you're running from the project root directory
cd path/to/resume_builder_project

# Then run the command
python -m app.cli parse resume.pdf
```

### "File not found" error

**Problem:** `FileNotFoundError: 'resume.pdf' not found`

**Solution:**
```bash
# Use absolute path or make sure file is in current directory
# Option 1: Full path
python -m app.cli parse "C:\Users\YourName\Documents\resume.pdf"

# Option 2: File in current directory
cd Downloads
python -m app.cli parse resume.pdf
```

### Streamlit not opening browser

**Problem:** Streamlit starts but browser doesn't open

**Solution:**
```bash
# Manually open the URL shown in terminal (usually http://localhost:8501)
# Or use:
streamlit run app/web_app.py --logger.level=debug
```

### Poor parsing results

**Common causes:**
1. **Heavily formatted PDF** - Save as PDF from Word instead of complex format
2. **Image-based PDF** - Rescan document or convert to standard PDF
3. **Unusual section names** - Use standard section headers (Experience, Skills, Education)
4. **Very short resume** - Needs minimum ~500 characters
5. **Different language** - Parser optimized for English

**Solutions:**
- Convert PDF to TXT and try CLI parsing
- Save resume in cleaner format
- Use standard section headers
- Add more detail to resume content

### Skill confidence too low

**Common causes:**
- Skill mentioned only once
- Skill embedded in bullet points (not in skills section)
- Skill name variant not recognized

**Solutions:**
- Add skill to explicit "Skills" section
- Use standard skill names (e.g., "React.js" vs "react")
- Multiple mentions increase confidence

---

## 📞 Getting Help

For issues or questions:
1. Check sample files in `samples/` directory
2. Run `run_tests.py` to verify system works
3. Check output JSON for detailed parsing information
4. Try simplified resume format if parsing fails

---

## 🎯 Best Practices

### For Best Resume Parsing:

1. **Use standard section headers:**
   - Professional Experience
   - Skills
   - Education
   - Summary (optional)

2. **Format skills clearly:**
   - Use a dedicated "Skills" section
   - List skills separated by commas or bullets
   - Use standard names (Python, not python)

3. **Include complete information:**
   - Email and/or phone number
   - Education details (degree, field, year)
   - Dates for experience entries

4. **Avoid:**
   - Complex formatting in PDFs
   - Using images in place of text
   - Non-standard section names

### For Best Job Description Results:

1. **Clear structure** with proper sections
2. **List requirements** (Required vs Optional)
3. **Use action verbs** for responsibilities
4. **Specify tools** in "Required Skills" section

---

## 📈 What's Evaluated

### Resume Completeness Score (0-1)
- **0.9-1.0**: Excellent - Complete resume with all sections
- **0.7-0.9**: Good - Most sections present
- **0.5-0.7**: Fair - Missing some sections
- **<0.5**: Poor - Critical sections missing

### Parsing Confidence (0-1)
- **0.9-1.0**: Very confident in results
- **0.7-0.9**: Confident in results
- **0.5-0.7**: Moderate confidence
- **<0.5**: Low confidence, review carefully

### Skill Confidence (0-1)
- Based on: frequency, source, embedding score, seniority level
- Color coded in web interface:
  - 🟢 Green: >0.8 (high confidence)
  - 🟡 Yellow: 0.6-0.8 (moderate)
  - 🔴 Red: <0.6 (low confidence)

---

Happy parsing! 🎉
