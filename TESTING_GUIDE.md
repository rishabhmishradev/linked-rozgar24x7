# Intelligence Layer Testing Guide

This guide explains how to run and understand the comprehensive test suite for the resume builder intelligence module.

## Quick Start

### Run All Tests
```bash
python -m pytest tests/intelligence/ -v
```

### Run Specific Test Category
```bash
# Unit tests only
python -m pytest tests/intelligence/test_*_detailed.py -v

# End-to-end integration tests
python -m pytest tests/intelligence/test_e2e_integration.py -v

# Original validation tests
python -m pytest tests/intelligence/test_intelligence_engines.py -v
```

### Run with Coverage
```bash
python -m pytest tests/intelligence/ --cov=app/intelligence --cov-report=html
```

## Test Structure

### 1. **Fixtures (conftest.py)**

Located in `tests/conftest.py`, provides reusable test data:

#### Resume Fixtures
- `junior_ml_resume` - Junior ML engineer with foundational skills
- `senior_ml_resume` - Senior ML engineer with 8+ years experience
- `fullstack_engineer_resume` - Fullstack developer with React/Node expertise

#### JD Fixtures
- `ml_engineer_jd` - Senior ML Engineer role
- `fullstack_engineer_jd` - Fullstack Engineer role

#### Alignment Result Fixtures
- `perfect_skill_alignment` - All required skills matched
- `partial_skill_alignment` - Mix of matched, weak, and missing
- `perfect_experience_alignment` - All responsibilities covered
- `partial_experience_alignment` - Mix of covered, partial, missing

#### Scenario Fixtures (Resume + JD + Expected Results)
- `junior_to_senior_ml_role` - Junior applying to senior role (expect gaps)
- `senior_to_senior_ml_role` - Senior to senior (expect excellent match)
- `fullstack_to_fullstack_role` - Good match scenario

**Usage:**
```python
def test_something(junior_ml_resume, ml_engineer_jd):
    """Test uses realistic resume and JD data from fixtures."""
    resume = junior_ml_resume
    jd = ml_engineer_jd
    # ... test logic
```

### 2. **Unit Tests**

#### test_skill_alignment_detailed.py
Tests the skill matching engine:

**Test Classes:**
- `TestSkillAlignmentBasics` - Exact matches, missing skills, empty inputs
- `TestMultiSkillContribution` - Multiple frameworks/libraries matching single skill
- `TestImportanceWeighting` - JD skill importance affects scoring
- `TestCrossSignalPenalty` - Experience evidence supporting skills
- `TestHighConfidenceSkills` - Extreme confidence values
- `TestInsightGeneration` - Structured insight output with ontology

**Run only skill tests:**
```bash
pytest tests/intelligence/test_skill_alignment_detailed.py -v
```

#### test_experience_alignment_detailed.py
Tests the experience/responsibility matching engine:

**Test Classes:**
- `TestExperienceAlignmentBasics` - Perfect, partial, missing coverage
- `TestMultiBulletEvidence` - Multiple bullets supporting responsibility
- `TestImportanceWeighting` - Responsibility importance weighting
- `TestTemporalWeighting` - Recency and employment type effects
- `TestPartialCoverage` - Covered vs partial thresholds
- `TestEdgeCases` - Special characters, duplicates, long text
- `TestWeightedScoreComputation` - Score calculation validation

**Run only experience tests:**
```bash
pytest tests/intelligence/test_experience_alignment_detailed.py -v
```

#### test_ats_engine_detailed.py
Tests the final ATS scoring engine:

**Test Classes:**
- `TestATSComponentScores` - Individual component scoring (skill, experience, impact, keyword, format)
- `TestPenalties` - Missing skill penalties and importance scaling
- `TestModuleConfidence` - Confidence scores for each engine
- `TestATSScoreAggregation` - Final score bounds and aggregation
- Tests for perfect vs poor matches achieving expected score ranges

**Run only ATS tests:**
```bash
pytest tests/intelligence/test_ats_engine_detailed.py -v
```

### 3. **End-to-End Integration Tests**

Located in `test_e2e_integration.py`, tests complete pipelines:

**Test Classes:**
- `TestFullPipeline` - Complete resume→JD→score pipeline for realistic scenarios
- `TestCrossModuleConsistency` - Signals propagate correctly across modules
- `TestScenarioVariations` - Real-world variations (strong skills/weak experience, etc.)
- `TestOutputStructure` - Verify all required fields in outputs

**Key Test Methods:**
- `test_junior_to_senior_role_pipeline()` - Complete workflow for junior→senior match
- `test_senior_to_senior_role_pipeline()` - Complete workflow for excellent match
- `test_cross_module_consistency()` - Gap analysis reflects skill alignment

**Run only integration tests:**
```bash
pytest tests/intelligence/test_e2e_integration.py -v
```

### 4. **Original Validation Tests**

Located in `test_intelligence_engines.py`:

These are the original high-level tests that validate the core functionality:
- Skill alignment multi-match contribution
- Experience alignment categorization
- Gap analysis critical/optional rules
- ATS engine component presence

```bash
pytest tests/intelligence/test_intelligence_engines.py -v
```

## Test Execution Patterns

### By Engine
```bash
# All skill alignment tests
pytest tests/intelligence/test_*_detailed.py -k skill_alignment -v

# All experience alignment tests
pytest tests/intelligence/test_*_detailed.py -k experience_alignment -v

# All ATS tests
pytest tests/intelligence/test_*_detailed.py -k ats_engine -v
```

### By Test Type
```bash
# Only unit tests
pytest tests/intelligence/test_*_detailed.py -v

# Only integration tests
pytest tests/intelligence/test_e2e_integration.py -v

# Only validation tests
pytest tests/intelligence/test_intelligence_engines.py -v
```

### By Scenario
```bash
# Junior to senior role scenario
pytest tests/intelligence/ -k "junior" -v

# Senior to senior
pytest tests/intelligence/ -k "senior_to_senior" -v

# Fullstack matching
pytest tests/intelligence/ -k "fullstack" -v
```

## Expected Test Results

### All Tests Should Pass
```
tests/intelligence/test_intelligence_engines.py::test_skill_alignment_uses_confidence_and_importance PASSED
tests/intelligence/test_intelligence_engines.py::test_experience_alignment_categorizes_coverage PASSED
tests/intelligence/test_intelligence_engines.py::test_gap_analysis_respects_critical_and_optional_rules PASSED
tests/intelligence/test_intelligence_engines.py::test_ats_engine_formula_components_present PASSED

tests/intelligence/test_skill_alignment_detailed.py::TestSkillAlignmentBasics::test_perfect_skill_match PASSED
... (30+ skill alignment tests)

tests/intelligence/test_experience_alignment_detailed.py::TestExperienceAlignmentBasics::test_perfect_responsibility_coverage PASSED
... (25+ experience alignment tests)

tests/intelligence/test_ats_engine_detailed.py::TestATSComponentScores::test_skill_score_from_matched_and_weak PASSED
... (20+ ATS engine tests)

tests/intelligence/test_e2e_integration.py::TestFullPipeline::test_junior_to_senior_role_pipeline PASSED
... (15+ end-to-end tests)
```

**Total: 90+ tests**

## Test Data Flow

```
Fixtures (conftest.py)
├── Resume data (junior, senior, fullstack)
├── JD data (ML engineer, fullstack engineer)
└── Pre-computed alignment results

↓

Unit Tests
├── Test individual engines in isolation
├── Test edge cases and extreme values
└── Test component-level behavior

↓

Integration Tests
├── Test full pipeline: resume→skills→experience→gaps→ATS
├── Test cross-module signal consistency
└── Test realistic scenario variations

↓

Test Results
├── Component scores
├── Penalty application
├── Module confidence
└── Final ATS score in expected range
```

## Common Test Patterns

### Testing a Skill Match
```python
def test_pytorch_matching(self):
    result = align_skills(
        resume_skills={"pytorch": {"confidence": 0.9}},
        jd_skills={"pytorch": 1.0},
    )
    assert len(result["matched"]) == 1
    assert result["matched"][0]["jd_skill"] == "pytorch"
    assert result["matched"][0]["weighted_score"] > 0.8
```

### Testing Multi-Skill Contribution
```python
def test_multiple_dl_frameworks(self):
    result = align_skills(
        resume_skills={
            "pytorch": {"confidence": 0.9},
            "tensorflow": {"confidence": 0.85},
        },
        jd_skills={"deep learning": 1.0},
        top_k_matches=2,  # Both frameworks contribute
    )
    assert len(result["matched"]) >= 1
    assert len(result["matched"][0]["top_matches"]) > 1
```

### Testing Experience Evidence
```python
def test_multi_evidence_bullets(self):
    result = align_experience(
        responsibilities=["Scale systems"],
        resume_bullets=[
            "Optimized queries by 40%",
            "Implemented caching for 100K RPS",
            "Designed horizontal scaling architecture",
        ],
        top_k_bullets=3,
    )
    if result["covered"]:
        assert len(result["covered"][0]["evidence_bullets"]) > 1
```

### Testing Full Pipeline
```python
def test_complete_pipeline(self, junior_ml_resume, ml_engineer_jd):
    # 1. Skill alignment
    skills = align_skills(...)
    
    # 2. Experience alignment
    experience = align_experience(...)
    
    # 3. Gap analysis
    gaps = analyze_gaps(skill_alignment=skills, ...)
    
    # 4. ATS scoring
    ats = compute_ats_score(...)
    
    # Verify signal propagation
    assert ats["ats_score"] in scenario["expected_ats_score_range"]
```

## Debugging Test Failures

### Check Fixture Data
```bash
# Print fixture content in test
def test_debug(self, junior_ml_resume):
    print(junior_ml_resume["entities"]["skills"])
    assert False  # Force failure to see print output

# Run with output
pytest tests/intelligence/test_example.py -v -s
```

### Check Intermediate Results
```bash
# Run single test with verbose output
pytest tests/intelligence/test_skill_alignment_detailed.py::TestSkillAlignmentBasics::test_perfect_skill_match -v -s
```

### Compare Scores
If score-based test fails, add debugging:
```python
def test_scoring(self):
    result1 = align_skills(...)
    result2 = align_skills(...)
    
    print(f"Result 1 score: {result1['matched'][0]['weighted_score']}")
    print(f"Result 2 score: {result2['matched'][0]['weighted_score']}")
    
    assert result1['matched'][0]['weighted_score'] > result2['matched'][0]['weighted_score']
```

## Performance Considerations

### Embeddings and Caching
The skill and experience alignment engines use cached embeddings (via `@lru_cache(maxsize=4096)`) for semantic similarity. First run may be slower as embeddings are computed.

### Test Execution Time
- Unit tests: ~30 seconds (running in parallel)
- Integration tests: ~20 seconds
- Full suite: ~1 minute

To run with timing:
```bash
pytest tests/intelligence/ -v --durations=10
```

## Continuous Integration

### Run All Tests with Coverage
```bash
python -m pytest tests/intelligence/ \
  --cov=app/intelligence \
  --cov-report=term-missing \
  --cov-report=html \
  -v
```

This generates an HTML coverage report in `htmlcov/` directory.

### Minimal Test Run (Smoke Test)
```bash
pytest tests/intelligence/test_intelligence_engines.py -v
```

## Extending Tests

### Add New Test Fixture
Edit `tests/conftest.py`:
```python
@pytest.fixture
def data_engineer_resume():
    """Resume for data engineer role."""
    return {
        "entities": {...},
        "metadata": {...},
    }
```

### Add New Unit Test
Create test method in appropriate `test_*_detailed.py`:
```python
def test_new_edge_case(self):
    """Description of what is tested."""
    result = align_skills(...)
    assert result["expected_field"] == expected_value
```

### Add New Integration Test
Add to `test_e2e_integration.py`:
```python
def test_new_scenario(self, new_resume_fixture, new_jd_fixture):
    """Full pipeline for new scenario."""
    # Execute through all 4 engines
    # Verify signals propagate correctly
```

## Test Maintenance

### Update Expected Score Ranges
If algorithm changes justify new ranges, update scenario fixtures:
```python
@pytest.fixture
def junior_to_senior_ml_role(...):
    return {
        ...
        "expected_ats_score_range": (0.45, 0.65),  # Adjust if needed
    }
```

### Refresh Test Data
Periodically review realistic scenarios to ensure they match production patterns:
```bash
# Check what scores real candidates get
pytest tests/intelligence/test_e2e_integration.py -v -s
```

## Summary

The intelligence layer testing includes:
- **✅ 4** original validation tests
- **✅ 30+** skill alignment unit tests
- **✅ 25+** experience alignment unit tests
- **✅ 20+** ATS engine unit tests
- **✅ 15+** end-to-end integration tests
- **✅ Comprehensive fixtures** for 3 resume types, 2 JD types, 3 scenarios
- **✅ Pytest configuration** with markers and best practices
- **✅ CI/CD ready** with coverage tracking

All tests focus on validating real-world matching scenarios and signal propagation through the intelligence pipeline.
