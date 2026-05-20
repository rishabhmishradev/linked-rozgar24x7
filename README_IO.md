# Resume Parser - Production Ready 🚀

A sophisticated, production-grade resume and job description parser with intelligent skill extraction, adaptive confidence scoring, and smart matching capabilities.

## ✨ Features

- 📄 **Multi-Format Support**: Parse PDF, DOCX, TXT, RTF files
- 🧠 **Intelligent Extraction**: ML-powered entity extraction with confidence scores
- 🎯 **Smart Skill Scoring**: Adaptive weighting based on experience level
- 📊 **Detailed Analysis**: Contact, experience, skills, education extraction
- 🔗 **Resume-JD Matching**: Compare resumes with job descriptions
- 🌐 **Web Interface**: Beautiful, non-technical user interface
- 💻 **CLI Tools**: Powerful command-line interface for developers
- 🧪 **Easy Testing**: Comprehensive test suite with sample files

## 🚀 Quick Start

### Option 1: Web Interface (Easiest!)
```bash
python quick_start.py
# Choose option 1 to launch web interface
```

### Option 2: Command Line
```bash
python -m app.cli parse resume.pdf --format summary
```

### Option 3: Python Code
```python
from app.parsing.resume_parser import ResumeParser

parser = ResumeParser()
result = parser.parse_file("resume.pdf")
print(result.entities)
```

## 📚 Documentation

- **[GETTING_STARTED.md](GETTING_STARTED.md)** - Quick setup guide
- **[PARSING_GUIDE.md](PARSING_GUIDE.md)** - Comprehensive user guide
- **[quick_start.py](quick_start.py)** - Interactive setup launcher

## 🎯 Using the Parser

### Web Interface (Recommended)
```bash
streamlit run app/web_app.py
```
- Upload resumes and job descriptions
- View beautiful formatted results
- Compare resume with JD
- Download JSON output

### Command Line Interface
```bash
# Parse resume with summary output
python -m app.cli parse resume.pdf --format summary

# Get full JSON output
python -m app.cli parse resume.pdf --format json --output result.json

# Parse job description
python -m app.cli parse-jd job_description.txt --format summary

# Parse with JD context for better matching
python -m app.cli parse resume.pdf --jd job_description.txt
```

### Programmatic Usage
```python
from app.parsing.resume_parser import ResumeParser
from app.parsing.jd_parser import parse_job_description

# Parse resume
parser = ResumeParser()
result = parser.parse_file("resume.pdf")

# Access results
contact = result.entities["contact"]
skills = result.entities["skills"]
experience = result.entities["experience"]
completeness = result.metadata["completeness_score"]

# Parse job description
jd_text = open("job_description.txt").read()
jd_result = parse_job_description(jd_text)

# Parse with JD context for risk-aware scoring
result = parser.parse_file("resume.pdf", jd_context={"text": jd_text})
```

## 🧪 Testing

### Easy Test Suite
```bash
# Run all tests
python run_tests.py
```

Validates:
- ✅ Text extraction accuracy
- ✅ Section detection
- ✅ Entity extraction
- ✅ Skill scoring & confidence
- ✅ JD parsing
- ✅ Resume-JD matching

### Sample Files
Located in `samples/` directory:
- `resume_senior_ml_engineer.txt` - 7+ years ML experience
- `resume_junior_web_developer.txt` - Fresh graduate
- `resume_mid_level_engineer.txt` - 4 years experience
- `jd_senior_ml_engineer.txt` - ML role
- `jd_fullstack_developer.txt` - Web dev role

### Automated Tests
```bash
# Run pytest
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

## 📋 What Gets Extracted

### From Resumes
```json
{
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
      "bullets": ["..."],
      "skills_inferred": ["Python", "PyTorch"]
    }
  ],
  "skills": [
    {
      "name": "Python",
      "confidence": 0.95,
      "frequency": 5,
      "score": 0.92,
      "source": ["experience", "summary"]
    }
  ],
  "education": [
    {
      "degree": "M.S.",
      "field": "Machine Learning",
      "school": "CMU",
      "year": "2015"
    }
  ]
}
```

### From Job Descriptions
```json
{
  "skills_required": ["Python", "Deep Learning", "PyTorch"],
  "skills_optional": ["AWS", "Kubernetes"],
  "responsibilities": ["Design ML models", "Optimize performance"],
  "tools": ["PyTorch", "TensorFlow"],
  "seniority": "senior",
  "importance": {
    "Python": 0.95,
    "Deep Learning": 0.88
  }
}
```

## 🏗️ Architecture

```
App Layer
├── CLI Interface (app/cli.py)
├── Web Interface (app/web_app.py)
│
Parsing Layer
├── Text Extractor (multi-format support)
├── Section Detector (heuristic + ML fallback)
├── Entity Extractor (skills, contact, experience, education)
├── Resume Parser (orchestrator)
└── JD Parser (job description analysis)

ML Components
├── Skill Graph (relationship mapping)
├── Embedding Model (SentenceTransformers)
├── Skill Scoring (adaptive weighting + penalties)
└── Quality Model (completeness analysis)
```

## 📦 Requirements

- Python 3.10+
- PyMuPDF (PDF extraction)
- SentenceTransformers (skill embeddings)
- spaCy (NLP processing)
- Streamlit (web interface)
- scikit-learn (TF-IDF processing)

Install with:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## 🎓 For Developers

### Key Classes

**ResumeParser**
```python
parser = ResumeParser()
result = parser.parse_file("resume.pdf")
result = parser.parse_text(text, jd_context=jd_dict)
```

**TextExtractor**
```python
extractor = TextExtractor()
text = extractor.extract("resume.pdf")
```

**Entity Extraction**
```python
from app.parsing.entity_extractor import extract_entities

entities = extract_entities(text, sections, jd_context)
# Returns: contact, skills, experience, education, keywords
```

**JD Parser**
```python
from app.parsing.jd_parser import parse_job_description

jd_result = parse_job_description(jd_text)
# Returns: skills_required, skills_optional, responsibilities, seniority
```

### Skill Scoring Algorithm

Confidence = (emb_weight × emb_score + freq_weight × freq_score + section_weight) - penalty

Where:
- **Embedding Score**: Similarity to skill catalog (0-1)
- **Frequency Score**: How often mentioned (0-1)
- **Section Weight**: Bonus for skills section (0-1)
- **Adaptive Weights**: Vary by experience level
  - Fresher (≤2 yrs): Embedding-focused (65%)
  - Experienced (≥7 yrs): Frequency-focused (40%)
  - Mid-level (3-6 yrs): Balanced (50%)
- **Penalty**: Reduces score for outdated, irrelevant, or domain-mismatched skills

## 📊 Output Formats

### Summary Format (CLI)
```
RESUME PARSING SUMMARY
=====================
Completeness Score: 0.85
Parsing Confidence: 0.92

📧 Contact Information:
   Email: john@example.com
   Phone: (555) 123-4567

💼 Experience (3 entries):
   • Senior ML Engineer at TechCorp (3 years)
   ...

🎯 Top Skills (42 total):
   • Python: 0.95
   • PyTorch: 0.92
   ...
```

### JSON Format (CLI)
Complete structured output with all details, confidence scores, and metadata.

### Web Interface
Interactive display with tabs for each section, color-coded confidence, and comparison views.

## ⚙️ Configuration

### Environment
- Set Python path: `export PYTHONPATH="${PYTHONPATH}:$(pwd)"`
- Current environment: `ml` conda environment

### Models
- Skill embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- NLP: `spacy/en_core_web_sm`
- Cached at startup for performance

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Module not found | Run from project root: `cd resume_builder_project` |
| Streamlit won't open | Manually visit `http://localhost:8501` |
| Poor parsing results | Use standard section headers, cleaner formatting |
| Dependencies fail | Upgrade pip: `python -m pip install --upgrade pip` |

See [PARSING_GUIDE.md](PARSING_GUIDE.md) for more troubleshooting.

## 📈 Project Status

✅ **Production Ready**
- All parsing modules complete and tested
- 6/6 automated tests passing
- Comprehensive documentation
- Sample test files included
- Web and CLI interfaces ready
- Easy testing infrastructure

## 📍 Roadmap

Future enhancements:
- [ ] Offline embedding fallback for air-gapped environments
- [ ] OCR support for image-based PDFs
- [ ] REST API endpoint
- [ ] Database persistence layer
- [ ] Golden file tests with real resume formats
- [ ] Advanced NLP for complex descriptions

## 📝 License & Credits

Built with:
- PyMuPDF for robust PDF extraction
- Sentence Transformers for semantic understanding
- spaCy for NLP processing
- Streamlit for beautiful interfaces
- scikit-learn for ML algorithms

## 🤝 Contributing

To contribute:
1. Create a feature branch
2. Make your changes
3. Ensure tests pass: `pytest tests/`
4. Submit a pull request

## 📞 Support

- See [GETTING_STARTED.md](GETTING_STARTED.md) for setup help
- Check [PARSING_GUIDE.md](PARSING_GUIDE.md) for detailed docs
- Run `python run_tests.py` to verify installation
- Review sample files in `samples/` directory

---

**Ready to parse? Try it now:**
```bash
python quick_start.py
```
