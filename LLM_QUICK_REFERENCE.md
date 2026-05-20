# LLM Integration Quick Reference

## 🚀 Getting Started (5 minutes)

### 1. Install
```bash
pip install -r requirements.txt
```

### 2. Set API Key
```bash
export GOOGLE_API_KEY="your-key-from-makersuite.google.com"
```

### 3. Run Web App
```bash
streamlit run app/web_app.py
```

### 4. Use It
- Select **"LLM Recommendations"** from sidebar
- Upload resume and job description
- Click analyze and view results

---

## 📁 File Locations

### Core Modules
| Module | Location | Purpose |
|--------|----------|---------|
| PromptBuilder | `app/llm_engine/prompt_builder.py` | Build prompts for Gemini |
| GeminiAPIClient | `app/llm_engine/gemini_client.py` | API communication |
| LLMAnalysisEngine | `app/llm_engine/llm_analysis_engine.py` | Orchestrate analysis |
| ResumeAnalysisService | `app/intelligence/resume_analysis_service.py` | End-to-end service |

### Web Interface
| File | Location | Purpose |
|------|----------|---------|
| Web App | `app/web_app.py` | Streamlit interface |
| New Mode | `app/web_app.py` (line ~1228) | `llm_recommendations_section()` |

### Tests
| File | Location | Purpose |
|------|----------|---------|
| Test Suite | `tests/intelligence/test_llm_integration.py` | 20+ unit & integration tests |

### Documentation
| File | Purpose |
|------|---------|
| `LLM_INTEGRATION_GUIDE.md` | Comprehensive guide (1500+ lines) |
| `LLM_IMPLEMENTATION_SUMMARY.md` | Overview and architecture |
| `LLM_INTEGRATION_CHECKLIST.md` | Verification checklist |

### Tools
| File | Purpose |
|------|---------|
| `llm_quick_start.py` | CLI tool for testing |

---

## 💻 Common Commands

### Run Web App
```bash
streamlit run app/web_app.py
```

### Run Tests
```bash
pytest tests/intelligence/test_llm_integration.py -v
```

### Run Quick Start
```bash
export GOOGLE_API_KEY="your-key"
python llm_quick_start.py
```

### Check Installed Packages
```bash
pip list | grep generativeai
pip list | grep pydantic
```

---

## 🔑 API Key Setup

### Option 1: Environment Variable (Recommended)
```bash
export GOOGLE_API_KEY="sk-...your-key..."
```

### Option 2: Provide in Web UI
Enter key in the API Key field when running LLM Recommendations

### Option 3: Check Current Key
```bash
echo $GOOGLE_API_KEY
```

---

## 🎯 Key Classes & Methods

### ResumeAnalysisService
```python
from app.intelligence.resume_analysis_service import ResumeAnalysisService

service = ResumeAnalysisService(gemini_api_key="key")

# Main method
result = service.analyze_resume_against_jd(
    resume_path="resume.pdf",
    jd_path="jd.txt",
    include_llm_recommendations=True
)

# Helper methods
score_summary = service.get_score_summary(ats_analysis)
refined = service.refine_recommendations(recs, feedback)
```

### LLMAnalysisEngine
```python
from app.llm_engine import LLMAnalysisEngine

engine = LLMAnalysisEngine(api_key="key")

# Generate recommendations
recs = engine.generate_recommendations(
    resume_data, jd_data, ats_analysis
)

# Refine recommendations
refined = engine.refine_recommendation(recs, feedback)

# Get quick tips
tips = engine.get_quick_tips(ats_analysis)
```

### GeminiAPIClient
```python
from app.llm_engine import GeminiAPIClient

client = GeminiAPIClient(api_key="key")
result = client.analyze_resume(prompt, max_retries=3)
```

### PromptBuilder
```python
from app.llm_engine import PromptBuilder

prompt = PromptBuilder.build_analysis_prompt(
    resume_data, jd_data, ats_analysis
)
```

---

## 📊 Response Format

**LLM returns structured JSON:**
```json
{
  "summary": "Overview",
  "bullet_improvements": [
    {
      "original_bullet": "...",
      "improved_bullet": "...",
      "improvement_reason": "...",
      "estimated_score_lift": 0.05,
      "key_additions": ["action_verb", "metric"]
    }
  ],
  "skill_suggestions": [
    {
      "skill_name": "...",
      "importance_level": "critical|high|medium",
      "why_important": "...",
      "suggested_proof": "...",
      "estimated_score_lift": 0.10
    }
  ],
  "gap_explanations": [
    {
      "responsibility_area": "...",
      "current_coverage": "...",
      "gap_reason": "...",
      "how_to_close": "...",
      "is_critical": true
    }
  ],
  "projected_score_after_fixes": 0.87,
  "top_priority_action": "...",
  "estimated_time_to_implement": "2-3 hours"
}
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: google.generativeai` | `pip install google-generativeai` |
| `ValueError: GOOGLE_API_KEY not provided` | Set env var or provide in UI |
| `JSONDecodeError` | Retry; check response format |
| `ValueError: Missing required keys` | Check response schema |
| API rate limit | Wait 60 seconds; implement caching |

---

## 📈 Performance

| Operation | Time |
|-----------|------|
| Resume parsing | 1-2 sec |
| JD parsing | 1-2 sec |
| ATS analysis | 0.5 sec |
| LLM recommendations | 5-10 sec |
| **Total** | **10-15 sec** |

**Cost**: ~$0.03 per analysis

---

## ✅ Testing

### Quick Test
```bash
python llm_quick_start.py
```

### Full Test Suite
```bash
pytest tests/intelligence/test_llm_integration.py -v
```

### Specific Test
```bash
pytest tests/intelligence/test_llm_integration.py::TestPromptBuilder -v
```

---

## 📚 Documentation

| Document | Content |
|----------|---------|
| `LLM_INTEGRATION_GUIDE.md` | Complete reference (1500+ lines) |
| `LLM_IMPLEMENTATION_SUMMARY.md` | Architecture & overview |
| `LLM_INTEGRATION_CHECKLIST.md` | Verification & status |
| This file | Quick reference |

---

## 🔗 External Resources

- **Google Gemini**: https://ai.google.dev/
- **API Key**: https://makersuite.google.com/app/apikey
- **Docs**: https://ai.google.dev/docs
- **Pricing**: Check Google Cloud Console

---

## ⚙️ Configuration

### Model Settings (`gemini_client.py`)
```python
generation_config={
    "temperature": 0.3,        # Low = consistent
    "top_p": 0.9,              # Diversity
    "top_k": 40,               # Sampling
    "max_output_tokens": 4096, # Response length
}
```

### Retry Settings
- Max retries: 3 (default)
- Backoff: Exponential
- Timeout: No limit

---

## 🎓 Example Workflow

```python
# 1. Initialize
from app.intelligence.resume_analysis_service import ResumeAnalysisService
service = ResumeAnalysisService(gemini_api_key="your-key")

# 2. Analyze
result = service.analyze_resume_against_jd(
    resume_path="resume.pdf",
    jd_path="job_description.txt"
)

# 3. Extract results
ats_score = result["ats_analysis"]["ats_score"]
recommendations = result["llm_recommendations"]
quick_tips = result["quick_tips"]

# 4. Display
print(f"ATS Score: {ats_score:.0%}")
print(f"Top Priority: {recommendations['top_priority_action']}")
print(f"Projected Score: {recommendations['projected_score_after_fixes']:.0%}")

# 5. Implement
for bullet in recommendations["bullet_improvements"]:
    print(f"Improve: {bullet['original_bullet']}")
    print(f"To: {bullet['improved_bullet']}")

# 6. Refine
refined = service.refine_recommendations(
    recommendations,
    feedback="Focus more on leadership"
)
```

---

## 🆘 Support

- **Questions**: Check `LLM_INTEGRATION_GUIDE.md`
- **Errors**: Check troubleshooting section above
- **Examples**: See code in modules
- **Tests**: Run test suite for examples
- **API Issues**: Check https://ai.google.dev/

---

**Version**: 1.0.0  
**Last Updated**: [Current Date]  
**Status**: ✅ Production Ready
