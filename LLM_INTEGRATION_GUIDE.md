# LLM Integration Guide

## Overview

This resume builder now includes **AI-powered LLM recommendations** powered by Google's Gemini API. The LLM engine provides:

- **Bullet Point Improvements**: Rewrite resume bullets with metrics and action verbs
- **Skill Gap Analysis**: Identify missing critical skills and how to add them
- **Coverage Gap Explanations**: Understand what job responsibilities aren't covered
- **Projected Score**: Get estimated ATS score after implementing suggestions
- **Priority Actions**: Clear, actionable next steps to maximize ATS match

## Architecture

The LLM integration consists of three main components:

### 1. **PromptBuilder** (`app/llm_engine/prompt_builder.py`)

Constructs structured prompts for the Gemini API.

**Key Features:**
- Formats resume data, job description data, and ATS analysis into a structured prompt
- Defines strict JSON schema requirements for model responses
- Enforces constraints: all metrics must be quantified, no generic advice
- Ensures consistent, schema-compliant output

**Main Methods:**
- `build_analysis_prompt()`: Creates the complete analysis prompt
- `_format_resume_data()`: Extracts and formats resume information
- `_format_jd_data()`: Extracts and formats job description information
- `_format_ats_analysis()`: Includes current ATS scores and evidence

**Example Prompt Structure:**
```
System Prompt: Expert ATS Analyzer
Task Instructions: Analyze resume, identify improvements, return JSON
JSON Schema: Define expected output structure
Resume Data: Parsed entities and metadata
JD Data: Skills and responsibilities
ATS Analysis: Current scores and evidence
```

### 2. **GeminiAPIClient** (`app/llm_engine/gemini_client.py`)

Handles communication with Google's Gemini API.

**Key Features:**
- Manages API authentication via `GOOGLE_API_KEY` environment variable
- Handles retries with exponential backoff (configurable max retries)
- Extracts JSON from model responses (handles both markdown and raw JSON)
- Validates response schema compliance
- Provides error logging and debugging

**Configuration:**
- Model: `gemini-1.5-pro`
- Temperature: 0.3 (for consistency)
- Max tokens: 4096
- Top-p: 0.9, Top-k: 40

**Main Methods:**
```python
client = GeminiAPIClient(api_key="your-api-key")
result = client.analyze_resume(prompt, max_retries=3)
```

### 3. **LLMAnalysisEngine** (`app/llm_engine/llm_analysis_engine.py`)

Orchestrates the analysis workflow.

**Key Features:**
- Combines PromptBuilder and GeminiAPIClient
- Generates comprehensive recommendations
- Provides quick improvement tips
- Supports refinement based on user feedback

**Main Methods:**
- `generate_recommendations()`: Full analysis with recommendations
- `refine_recommendation()`: Refine recommendations based on feedback
- `get_quick_tips()`: Generate 3-5 quick improvement tips

### 4. **ResumeAnalysisService** (`app/intelligence/resume_analysis_service.py`)

High-level service combining ATS engine with LLM analysis.

**End-to-End Workflow:**
1. Parse resume → Extract entities and metadata
2. Parse JD → Extract skills and responsibilities
3. Perform ATS analysis → Get component scores and evidence
4. Generate LLM recommendations → Get actionable improvements
5. Return comprehensive analysis with all insights

**Methods:**
```python
service = ResumeAnalysisService(gemini_api_key="key")
result = service.analyze_resume_against_jd(
    resume_path="/path/to/resume.pdf",
    jd_path="/path/to/jd.txt",
    include_llm_recommendations=True
)
```

## Response Schema

The LLM returns recommendations in this standardized JSON format:

```json
{
  "summary": "High-level overview (max 200 chars)",
  "bullet_improvements": [
    {
      "original_bullet": "Original resume bullet",
      "improved_bullet": "Improved version with action verb + metric",
      "improvement_reason": "Why this improves ATS match",
      "estimated_score_lift": 0.05,
      "key_additions": ["action_verb", "metric", "scale"]
    }
  ],
  "skill_suggestions": [
    {
      "skill_name": "Missing skill",
      "importance_level": "critical|high|medium",
      "why_important": "Why this skill matters",
      "suggested_proof": "How to demonstrate this skill",
      "estimated_score_lift": 0.10
    }
  ],
  "gap_explanations": [
    {
      "responsibility_area": "JD responsibility not covered",
      "current_coverage": "What resume shows now",
      "gap_reason": "Why gap exists",
      "how_to_close": "Specific steps to address",
      "is_critical": true
    }
  ],
  "projected_score_after_fixes": 0.87,
  "top_priority_action": "Most impactful action to take",
  "estimated_time_to_implement": "2-3 hours"
}
```

## Web Interface Integration

The new **"LLM Recommendations"** mode in the Streamlit web app provides:

### UI Flow:
1. **Upload Resume & JD**: Accept both files
2. **Provide API Key**: Optional (defaults to environment variable)
3. **Run Analysis**: Performs full ATS + LLM analysis
4. **Display Results**:
   - ATS score summary with interpretation
   - Component breakdown (Skill, Experience, Impact, Format)
   - Quick improvement tips
   - Detailed recommendations
     - Bullet improvements with before/after
     - Skills to add with proof strategy
     - Coverage gaps and how to close them
   - Projected score after implementing changes
5. **Download**: JSON exports of full analysis and recommendations

### Key Features:
- Real-time progress indicators
- Expandable sections for detailed information
- Color-coded importance levels
- Download buttons for full analysis
- Error handling with helpful error messages

## Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `google-generativeai>=0.3.0`: For Gemini API access
- `pydantic>=2.0.0`: For schema validation

### 2. Get Google API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key and save it securely

### 3. Set Environment Variable (Optional)

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

Or provide the key directly in the web UI.

### 4. Run the Web App

```bash
streamlit run app/web_app.py
```

Select **"LLM Recommendations"** from the sidebar menu.

## Usage Examples

### Using ResumeAnalysisService

```python
from app.intelligence.resume_analysis_service import ResumeAnalysisService

# Initialize service
service = ResumeAnalysisService(gemini_api_key="your-key")

# Perform full analysis
result = service.analyze_resume_against_jd(
    resume_path="resume.pdf",
    jd_path="job_description.txt"
)

# Access results
ats_analysis = result["ats_analysis"]
recommendations = result["llm_recommendations"]
quick_tips = result["quick_tips"]

# Get score interpretation
score_summary = service.get_score_summary(ats_analysis)
print(f"Score: {score_summary['overall_score']:.0%}")
print(f"Interpretation: {score_summary['interpretation']}")
```

### Using LLMAnalysisEngine Directly

```python
from app.llm_engine import LLMAnalysisEngine

engine = LLMAnalysisEngine(api_key="your-key")

# Generate recommendations
recommendations = engine.generate_recommendations(
    resume_data=parsed_resume,
    jd_data=parsed_jd,
    ats_analysis=ats_scores
)

# Get quick tips
tips = engine.get_quick_tips(ats_scores)

# Refine based on feedback
refined = engine.refine_recommendation(
    original_recommendation=recommendations,
    feedback="I want to emphasize leadership more"
)
```

## Configuration

### Environment Variables

```
GOOGLE_API_KEY=<your-api-key>  # Required for API access
```

### Model Configuration

Edit in `gemini_client.py`:
- **Temperature**: Controls creativity (0.3 = consistent, 1.0 = creative)
- **Max output tokens**: Maximum response length (default: 4096)
- **Top-p**: Diversity sampling parameter (default: 0.9)
- **Top-k**: Top-k sampling parameter (default: 40)

### Prompt Configuration

Edit in `prompt_builder.py`:
- System prompt to adjust tone and expertise
- Task instructions for goals and constraints
- Schema enforcement for strict output format

## Error Handling

### Common Issues

**1. Missing API Key**
```
ValueError: GOOGLE_API_KEY not provided and not found in environment
```
**Solution**: Set `GOOGLE_API_KEY` environment variable or provide key in UI

**2. Invalid JSON Response**
```
ValueError: Failed to extract JSON from response
```
**Solution**: Retry or check model temperature is low (0.3)

**3. Schema Validation Error**
```
ValueError: Missing required keys: {...}
```
**Solution**: Ensure response includes all required fields

**4. API Rate Limits**
```
Service temporarily unavailable
```
**Solution**: Implement backoff and retry logic (already included)

## Performance & Optimization

### Token Usage
- Typical analysis: ~3000-4000 tokens (prompt + response)
- Cost at $0.0075/1M tokens: ~$0.03 per analysis

### Optimization Tips
1. **Reduce prompt size**: Limit to top 5 bullets, skills, gaps
2. **Batch processing**: Analyze multiple resumes together
3. **Cache analysis**: Store results to avoid re-running
4. **Parallel processing**: Analyze multiple resume/JD pairs concurrently

### Benchmarks
- Parse resume: ~1-2 seconds
- Parse JD: ~1-2 seconds
- Run ATS analysis: ~0.5 seconds
- Generate LLM recommendations: ~5-10 seconds
- **Total end-to-end**: ~10-15 seconds

## Prompt Engineering Best Practices

The prompts are carefully designed to:

1. **Enforce JSON Schema**: Strict format requirements prevent parsing errors
2. **No Generic Advice**: Require specific, evidence-based recommendations
3. **Quantify Everything**: All metrics must include numbers, percentages, or scales
4. **Action-Oriented**: All improvements must be immediately implementable
5. **Flag Unrealistic Metrics**: Guard against >100% improvements without justification

### Key Prompt Directives:
- "All suggested bullets MUST start with action verbs"
- "All improvements MUST include quantification"
- "Be specific to THIS role and THIS resume"
- "JSON output ONLY; no extra text"
- "Flag unrealistic metrics"

## Testing

### Unit Tests

```bash
pytest tests/ -v
```

### Integration Tests

```bash
pytest tests/intelligence/test_e2e_integration.py -v
```

### Manual Testing

```python
# Test with sample files
python quick_start.py
```

## Limitations & Future Improvements

### Current Limitations
- Requires valid Google API key
- Depends on Gemini availability
- Rate limits apply based on API tier
- Temperature is fixed at 0.3 for consistency

### Future Improvements
- Support for other LLM providers (OpenAI, Claude, etc.)
- Fine-tuned resume-specific models
- Batch analysis for multiple candidates
- Caching layer to reduce API calls
- User feedback loop to improve recommendations
- Custom rules for specific industries
- Real-time collaboration features

## Troubleshooting

### Verification Checklist

1. ✅ API key is valid and active
2. ✅ `google-generativeai` is installed
3. ✅ Resume and JD files are readable
4. ✅ Files are in supported format (PDF, DOCX, TXT)
5. ✅ Network connection is active
6. ✅ API quota is not exceeded

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check logs for:
- Prompt construction details
- API request/response
- JSON parsing steps
- Schema validation results

## API Reference

### ResumeAnalysisService

```python
class ResumeAnalysisService:
    def __init__(self, gemini_api_key: Optional[str] = None)
    def analyze_resume_against_jd(
        resume_path: str,
        jd_path: str,
        include_llm_recommendations: bool = True
    ) -> Dict[str, Any]
    def get_score_summary(ats_analysis: Dict[str, Any]) -> Dict[str, Any]
    def refine_recommendations(
        original_recommendations: Dict[str, Any],
        user_feedback: str
    ) -> Dict[str, Any]
```

### LLMAnalysisEngine

```python
class LLMAnalysisEngine:
    def __init__(self, api_key: Optional[str] = None)
    def generate_recommendations(
        resume_data: Dict[str, Any],
        jd_data: Dict[str, Any],
        ats_analysis: Dict[str, Any]
    ) -> Dict[str, Any]
    def refine_recommendation(
        original_recommendation: Dict[str, Any],
        feedback: str
    ) -> Dict[str, Any]
    def get_quick_tips(ats_analysis: Dict[str, Any]) -> list
```

### GeminiAPIClient

```python
class GeminiAPIClient:
    def __init__(self, api_key: Optional[str] = None)
    def analyze_resume(prompt: str, max_retries: int = 3) -> Dict[str, Any]
    def get_model_info() -> Dict[str, Any]
```

## Contributing

To extend the LLM integration:

1. **Add new recommendation types**: Extend `PromptBuilder.SCHEMA_ENFORCEMENT`
2. **Support new LLM providers**: Implement provider-specific client
3. **Improve prompt engineering**: Update `PromptBuilder` prompts
4. **Add validation rules**: Extend `GeminiAPIClient._validate_schema()`
5. **Optimize performance**: Cache results, batch processing

## License

Same as the main resume_builder_project.

## Support

For issues or questions:
1. Check this guide's troubleshooting section
2. Review [Google Gemini Documentation](https://ai.google.dev/)
3. Check project issues on GitHub
4. Enable debug logging and share output
