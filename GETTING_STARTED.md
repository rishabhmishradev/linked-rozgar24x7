# Getting Started with Resume Parser

Welcome! This guide will help you get the Resume Parser up and running in less than 5 minutes.

## 🎯 Three Ways to Use It

### 1️⃣ **Web Interface** (Easiest - No Command Line Required!)

Perfect for non-technical users. Beautiful, interactive interface.

```bash
python quick_start.py
```

Then choose option `1` from the menu.

### 2️⃣ **Command Line** (For Power Users)

Use the CLI for scripting and automation.

```bash
# Parse a resume
python -m app.cli parse resume.pdf --format summary

# Parse a job description
python -m app.cli parse-jd job.txt --format summary
```

### 3️⃣ **Python Code** (For Developers)

Integrate into your applications.

```python
from app.parsing.resume_parser import ResumeParser

parser = ResumeParser()
result = parser.parse_file("resume.pdf")
print(result.entities['skills'])
```

### 4️⃣ **FastAPI Backend** (Frontend Integration)

Use this when running the Next.js frontend with real backend APIs.

```bash
python -m uvicorn app.api_server:app --host 0.0.0.0 --port 8000 --reload
```

API docs are available at:

```text
http://localhost:8000/docs
```

---

## 📋 Setup Checklist

### ✅ Step 1: Install Python (if needed)

- **Requirement:** Python 3.10 or higher
- **Check your version:** `python --version`
- **Download:** https://www.python.org/downloads/

### ✅ Step 2: Install Dependencies

```bash
# On Windows
pip install -r requirements.txt

# On Mac/Linux
pip3 install -r requirements.txt
```

### ✅ Step 3: Download ML Models (One-time Setup)

```bash
python -m spacy download en_core_web_sm
```

### ✅ Step 4: Verify Installation

```bash
python run_tests.py
```

Should show: `✅ All tests passed!`

---

## 🚀 Quick Start Options

### For Non-Technical Users

```bash
python quick_start.py
```

This launches an interactive menu with everything you need.

### For Technical Users

```bash
# Just start the web app
streamlit run app/web_app.py

# Or use the CLI
python -m app.cli parse samples/resume_senior_ml_engineer.txt --format summary

# Or run the API backend
python -m uvicorn app.api_server:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📁 What's Included

```
resume_builder_project/
├── app/
│   ├── cli.py                 # Command-line interface
│   ├── web_app.py            # Web interface (Streamlit)
│   └── parsing/              # Core parsing modules
│       ├── resume_parser.py
│       ├── text_extractor.py
│       ├── section_detector.py
│       ├── entity_extractor.py
│       └── jd_parser.py
├── samples/                   # Example files for testing
│   ├── resume_*.txt
│   └── jd_*.txt
├── tests/                     # Automated tests
├── quick_start.py            # Interactive setup & launcher
├── run_tests.py              # Test suite
├── PARSING_GUIDE.md          # Detailed documentation
└── requirements.txt          # Python dependencies
```

---

## 🎯 Common Tasks

### Parse a Resume

```bash
# Web interface (easiest)
streamlit run app/web_app.py

# Or command line
python -m app.cli parse my_resume.pdf --format summary
```

### Compare Resume with Job Description

```bash
python -m app.cli parse resume.pdf --jd job_description.txt --format summary
```

### Run Tests on Sample Files

```bash
python run_tests.py
```

### Get Full JSON Output

```bash
python -m app.cli parse resume.pdf --format json --output result.json
```

---

## 💡 Tips

- **Web interface is easiest** for most users
- **Sample files** are in `samples/` for testing
- **Read PARSING_GUIDE.md** for detailed documentation
- **Run tests** to verify everything works

---

## ❓ Troubleshooting

### "ModuleNotFoundError" Error

```bash
# Make sure you're in the project directory
cd path/to/resume_builder_project

# Try again
python -m app.cli parse resume.pdf
```

### Dependencies Won't Install

```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Then try installing requirements
pip install -r requirements.txt
```

### Streamlit Not Opening

The web app should open automatically. If not:
1. Check terminal for the URL (usually `http://localhost:8501`)
2. Copy and paste into your browser

---

## 📚 Full Documentation

For comprehensive documentation, see:
- **[PARSING_GUIDE.md](PARSING_GUIDE.md)** - Complete user guide
- **[README.md](README.md)** - Project overview
- Sample files in `samples/` directory

---

## 🎉 You're Ready!

Choose your preferred method above and get started:

1. **Easiest:** `python quick_start.py`
2. **Web:** `streamlit run app/web_app.py`
3. **CLI:** `python -m app.cli parse resume.pdf --format summary`

Happy parsing! 🚀
----------------------------------------------------------------------