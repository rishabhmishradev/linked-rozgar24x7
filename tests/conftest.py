"""
Pytest configuration and shared test fixtures for the resume builder project.

Provides realistic resume, JD, and alignment data for comprehensive testing across
skill matching, experience alignment, gap analysis, and ATS scoring.
"""

import pytest
from typing import Any, Dict, List


# ============================================================================
# RESUME FIXTURES - Realistic candidate profiles
# ============================================================================


@pytest.fixture
def junior_ml_resume() -> Dict[str, Any]:
    """Junior ML engineer resume with foundational skills but limited experience."""
    return {
        "raw_text": """
        JOHN DOE
        john.doe@email.com | (555) 123-4567
        
        PROFESSIONAL SUMMARY
        Recent CS graduate with strong foundation in Python and ML fundamentals.
        
        EXPERIENCE
        Machine Learning Intern, TechCorp
        June 2025 - Present
        • Built image classification model using PyTorch and achieved 92% accuracy
        • Implemented data pipeline to process 100K+ customer records using SQL
        • Deployed model to production using Docker containers
        
        EDUCATION
        BS Computer Science, State University (2025)
        
        SKILLS
        Languages: Python, SQL, JavaScript
        ML/Data: PyTorch, TensorFlow, Pandas, NumPy
        Tools: Docker, Git, Jupyter
        """,
        "sections": {
            "summary": "Recent CS graduate with strong foundation in Python and ML fundamentals.",
            "experience": [
                {
                    "text": "Machine Learning Intern, TechCorp",
                    "bullets": [
                        "Built image classification model using PyTorch and achieved 92% accuracy",
                        "Implemented data pipeline to process 100K+ customer records using SQL",
                        "Deployed model to production using Docker containers",
                    ],
                    "company": "TechCorp",
                    "role": "Machine Learning Intern",
                    "start_year": 2025,
                    "end_year": 2026,
                }
            ],
            "education": [{"degree": "BS", "field": "Computer Science", "year": 2025}],
        },
        "entities": {
            "skills": {
                "python": {"confidence": 0.85},
                "sql": {"confidence": 0.75},
                "pytorch": {"confidence": 0.8},
                "tensorflow": {"confidence": 0.6},
                "docker": {"confidence": 0.7},
                "pandas": {"confidence": 0.75},
                "git": {"confidence": 0.8},
            },
            "experience": [
                {
                    "title": "Machine Learning Intern",
                    "company": "TechCorp",
                    "bullets": [
                        "Built image classification model using PyTorch and achieved 92% accuracy",
                        "Implemented data pipeline to process 100K+ customer records using SQL",
                        "Deployed model to production using Docker containers",
                    ],
                }
            ],
            "education": ["BS Computer Science"],
            "keywords": ["Python", "ML", "PyTorch", "Docker", "Data Pipeline"],
        },
        "metadata": {
            "completeness_score": 0.82,
            "parsing_confidence": 0.91,
            "quality_warnings": [],
            "estimated_seniority": "junior",
        },
    }


@pytest.fixture
def senior_ml_resume() -> Dict[str, Any]:
    """Senior ML engineer with extensive experience and deep expertise."""
    return {
        "raw_text": """
        DR. JANE SMITH
        jane.smith@email.com | LinkedIn.com/in/janesmith
        
        EXECUTIVE SUMMARY
        Senior ML Engineer with 8+ years building scalable ML systems at large scale.
        
        EXPERIENCE
        Senior ML Engineer, BigTech Inc.
        2021 - Present
        • Led team of 4 engineers building recommendation system serving 10M+ users
        • Reduced model inference latency by 40% through quantization and caching
        • Mentored 3 junior engineers; led 12+ architecture review discussions
        • Implemented MLOps pipeline with Kubernetes and Airflow for model deployment
        
        ML Engineer, CloudCorp
        2017 - 2021
        • Built deep learning models using PyTorch and TensorFlow
        • Managed large-scale data pipelines processing 500GB+ daily data
        • Optimized SQL queries and database design for analytics workloads
        
        EDUCATION
        PhD Computer Science (Machine Learning), Top University (2017)
        BS Mathematics, State University (2015)
        
        SKILLS
        Languages: Python, SQL, Java, C++
        ML/AI: PyTorch, TensorFlow, Scikit-learn, Keras, XGBoost
        Data: Spark, Hadoop, Airflow, SQL
        DevOps: Docker, Kubernetes, GCP, AWS, CI/CD
        Tools: Git, Jupyter, MLFlow, Kubernetes
        """,
        "sections": {
            "experience": [
                {
                    "company": "BigTech Inc",
                    "role": "Senior ML Engineer",
                    "bullets": [
                        "Led team of 4 engineers building recommendation system serving 10M+ users",
                        "Reduced model inference latency by 40% through quantization and caching",
                        "Mentored 3 junior engineers; led 12+ architecture review discussions",
                        "Implemented MLOps pipeline with Kubernetes and Airflow for model deployment",
                    ],
                    "start_year": 2021,
                    "end_year": 2026,
                },
                {
                    "company": "CloudCorp",
                    "role": "ML Engineer",
                    "bullets": [
                        "Built deep learning models using PyTorch and TensorFlow",
                        "Managed large-scale data pipelines processing 500GB+ daily data",
                        "Optimized SQL queries and database design for analytics workloads",
                    ],
                    "start_year": 2017,
                    "end_year": 2021,
                },
            ]
        },
        "entities": {
            "skills": {
                "python": {"confidence": 0.98},
                "pytorch": {"confidence": 0.95},
                "tensorflow": {"confidence": 0.92},
                "sql": {"confidence": 0.9},
                "kubernetes": {"confidence": 0.88},
                "docker": {"confidence": 0.92},
                "apache spark": {"confidence": 0.85},
                "java": {"confidence": 0.8},
                "airflow": {"confidence": 0.86},
                "mlflow": {"confidence": 0.84},
                "scikit-learn": {"confidence": 0.92},
                "gcp": {"confidence": 0.85},
                "aws": {"confidence": 0.82},
            },
            "experience": [
                {
                    "title": "Senior ML Engineer",
                    "company": "BigTech Inc",
                    "bullets": [
                        "Led team of 4 engineers building recommendation system serving 10M+ users",
                        "Reduced model inference latency by 40% through quantization and caching",
                        "Mentored 3 junior engineers; led 12+ architecture review discussions",
                        "Implemented MLOps pipeline with Kubernetes and Airflow for model deployment",
                    ],
                }
            ],
            "keywords": [
                "Python",
                "PyTorch",
                "Kubernetes",
                "MLOps",
                "Leadership",
                "Mentoring",
            ],
        },
        "metadata": {
            "completeness_score": 0.94,
            "parsing_confidence": 0.96,
            "quality_warnings": [],
            "estimated_seniority": "senior",
        },
    }


@pytest.fixture
def fullstack_engineer_resume() -> Dict[str, Any]:
    """Fullstack engineer with web and backend experience."""
    return {
        "raw_text": """
        ALEX JOHNSON
        alex@email.com | github.com/alexjohnson
        
        FULLSTACK ENGINEER
        5 years building scalable web applications
        
        EXPERIENCE
        Senior Fullstack Engineer, WebCorp
        2021 - Present
        • Led frontend architecture migration from jQuery to React
        • Designed REST APIs handling 100K RPS using Node.js and Express
        • Optimized database queries reducing load times by 60%
        • Deployed infrastructure on AWS using Docker and Kubernetes
        
        SKILLS
        Frontend: React, JavaScript, TypeScript, HTML/CSS, Redux
        Backend: Node.js, Python, Java, PostgreSQL, MongoDB
        DevOps: Docker, Kubernetes, AWS, CI/CD, Git
        """,
        "sections": {},
        "entities": {
            "skills": {
                "react": {"confidence": 0.9},
                "javascript": {"confidence": 0.92},
                "typescript": {"confidence": 0.85},
                "node.js": {"confidence": 0.88},
                "python": {"confidence": 0.75},
                "postgresql": {"confidence": 0.85},
                "docker": {"confidence": 0.8},
                "kubernetes": {"confidence": 0.75},
                "aws": {"confidence": 0.78},
            },
            "experience": [],
            "keywords": ["React", "Node.js", "API", "Database", "AWS"],
        },
        "metadata": {
            "completeness_score": 0.75,
            "parsing_confidence": 0.88,
            "quality_warnings": ["Limited experience details"],
            "estimated_seniority": "mid",
        },
    }


# ============================================================================
# JD FIXTURES - Job descriptions for different roles
# ============================================================================


@pytest.fixture
def ml_engineer_jd() -> Dict[str, Any]:
    """Job description for ML Engineer role."""
    return {
        "raw_text": """
        SENIOR ML ENGINEER - AI/ML TEAM
        
        We're looking for a Senior ML Engineer to lead our AI platform development.
        
        RESPONSIBILITIES
        • Design and deploy machine learning models in production environments
        • Lead architecture reviews and mentor junior engineers
        • Implement scalable data pipelines handling 100M+ events daily
        • Optimize model performance and manage ML infrastructure
        • Collaborate with product teams to define ML strategy
        
        REQUIRED SKILLS
        • 5+ years ML/AI engineering experience
        • Expert-level Python programming
        • Deep learning frameworks (PyTorch preferred)
        • Experience with Kubernetes and containerization
        • SQL and relational databases
        
        NICE-TO-HAVE
        • Leadership/mentoring experience
        • Large-scale distributed systems experience
        • GCP or AWS cloud platform
        • MLOps best practices
        """,
        "skills_required": {
            "python": 1.0,
            "pytorch": 0.95,
            "kubernetes": 0.85,
            "sql": 0.8,
            "machine learning": 0.95,
        },
        "skills_optional": {
            "tensorflow": 0.6,
            "gcp": 0.5,
            "aws": 0.5,
            "mlops": 0.6,
            "mentoring": 0.4,
        },
        "responsibilities": [
            "Design and deploy machine learning models in production environments",
            "Lead architecture reviews and mentor junior engineers",
            "Implement scalable data pipelines handling 100M+ events daily",
            "Optimize model performance and manage ML infrastructure",
            "Collaborate with product teams to define ML strategy",
        ],
        "seniority_level": "senior",
        "importance_weights": {
            "python": 1.0,
            "pytorch": 0.95,
            "kubernetes": 0.85,
            "sql": 0.8,
            "machine learning": 0.95,
            "mentoring": 0.6,
            "gcp": 0.4,
            "aws": 0.4,
        },
    }


@pytest.fixture
def fullstack_engineer_jd() -> Dict[str, Any]:
    """Job description for Fullstack Engineer role."""
    return {
        "raw_text": """
        FULLSTACK ENGINEER
        
        Build the next generation of our web platform.
        
        RESPONSIBILITIES
        • Develop responsive React frontends
        • Build scalable REST APIs with Node.js or Python
        • Design and optimize database schemas
        • Deploy and monitor production applications
        
        REQUIRED SKILLS
        • React or Vue.js experience
        • Node.js or Python backend development
        • PostgreSQL or similar relational database
        • Docker containerization
        
        NICE-TO-HAVE
        • Kubernetes experience
        • AWS or GCP cloud experience
        • TypeScript expertise
        """,
        "skills_required": {
            "react": 0.95,
            "javascript": 0.9,
            "node.js": 0.85,
            "postgresql": 0.8,
            "docker": 0.8,
        },
        "skills_optional": {
            "typescript": 0.6,
            "kubernetes": 0.5,
            "aws": 0.5,
        },
        "responsibilities": [
            "Develop responsive React frontends",
            "Build scalable REST APIs with Node.js or Python",
            "Design and optimize database schemas",
            "Deploy and monitor production applications",
        ],
        "seniority_level": "mid",
        "importance_weights": {
            "react": 0.95,
            "javascript": 0.9,
            "node.js": 0.85,
            "postgresql": 0.8,
            "docker": 0.8,
            "typescript": 0.5,
            "kubernetes": 0.3,
        },
    }


# ============================================================================
# ALIGNMENT RESULT FIXTURES - Pre-computed alignment data for testing
# ============================================================================


@pytest.fixture
def perfect_skill_alignment() -> Dict[str, Any]:
    """Result when resume skills perfectly match JD requirements."""
    return {
        "matched": [
            {
                "jd_skill": "python",
                "jd_importance": 1.0,
                "weighted_score": 0.96,
                "resume_matches": ["python"],
                "confidence": 0.95,
                "top_matches": [
                    {"skill": "python", "similarity": 0.99, "confidence": 0.98}
                ],
                "cross_signal": "experience_evidence_strong",
            },
            {
                "jd_skill": "pytorch",
                "jd_importance": 0.95,
                "weighted_score": 0.94,
                "resume_matches": ["pytorch"],
                "confidence": 0.92,
                "top_matches": [
                    {"skill": "pytorch", "similarity": 0.98, "confidence": 0.95}
                ],
                "cross_signal": "experience_evidence_strong",
            },
        ],
        "weak": [],
        "missing": [],
        "insights": [
            {
                "issue": "All critical skills matched",
                "why_it_matters": "Strong skill alignment with JD requirements",
                "impact": "high",
                "fix": "Review technical depth in interviews",
            }
        ],
    }


@pytest.fixture
def partial_skill_alignment() -> Dict[str, Any]:
    """Result with some matched, some weak, some missing skills."""
    return {
        "matched": [
            {
                "jd_skill": "python",
                "jd_importance": 1.0,
                "weighted_score": 0.88,
                "resume_matches": ["python"],
                "top_matches": [
                    {"skill": "python", "similarity": 0.99, "confidence": 0.88}
                ],
            }
        ],
        "weak": [
            {
                "jd_skill": "pytorch",
                "jd_importance": 0.95,
                "weighted_score": 0.45,
                "resume_matches": ["tensorflow"],
                "top_matches": [
                    {"skill": "tensorflow", "similarity": 0.65, "confidence": 0.7}
                ],
                "cross_signal": "experience_evidence_weak",
            }
        ],
        "missing": [
            {
                "jd_skill": "kubernetes",
                "jd_importance": 0.85,
                "resume_matches": [],
                "impact": "high",
            }
        ],
        "insights": [
            {
                "issue": "PyTorch weakness",
                "why_it_matters": "Role requires deep learning framework expertise",
                "impact": "medium",
                "fix": "Ask about framework learning ability",
            }
        ],
    }


@pytest.fixture
def perfect_experience_alignment() -> Dict[str, Any]:
    """Result when resume experience covers all JD responsibilities."""
    return {
        "covered": [
            {
                "jd_responsibility": "Design and deploy machine learning models in production environments",
                "similarity": 0.92,
                "weighted_score": 0.92,
                "importance": 0.95,
                "evidence_bullets": [
                    {
                        "bullet": "Deployed ML models to production using Docker and Kubernetes",
                        "temporal_similarity": 0.92,
                        "recency": 1.0,
                    }
                ],
            },
            {
                "jd_responsibility": "Lead architecture reviews and mentor junior engineers",
                "similarity": 0.88,
                "weighted_score": 0.82,
                "importance": 0.6,
                "evidence_bullets": [
                    {
                        "bullet": "Mentored 3 junior engineers; led 12+ architecture review discussions",
                        "temporal_similarity": 0.88,
                        "recency": 1.0,
                    }
                ],
            },
        ],
        "partial": [],
        "missing": [],
        "insights": [],
    }


@pytest.fixture
def partial_experience_alignment() -> Dict[str, Any]:
    """Result with some covered, some partial, some missing responsibilities."""
    return {
        "covered": [
            {
                "jd_responsibility": "Design and deploy machine learning models in production environments",
                "similarity": 0.85,
                "weighted_score": 0.85,
                "importance": 0.95,
                "evidence_bullets": [
                    {
                        "bullet": "Built image classification model using PyTorch",
                        "temporal_similarity": 0.85,
                        "recency": 1.0,
                    }
                ],
            }
        ],
        "partial": [
            {
                "jd_responsibility": "Implement scalable data pipelines",
                "similarity": 0.58,
                "weighted_score": 0.52,
                "importance": 0.85,
                "evidence_bullets": [
                    {
                        "bullet": "Implemented data pipeline to process 100K+ records using SQL",
                        "temporal_similarity": 0.58,
                        "recency": 0.95,
                    }
                ],
            }
        ],
        "missing": [
            {
                "jd_responsibility": "Lead architecture reviews and mentor junior engineers",
                "similarity": 0.1,
                "importance": 0.6,
            }
        ],
        "insights": [],
    }


# ============================================================================
# SAMPLE TEST SCENARIOS - Bundled resume + JD + expected results
# ============================================================================


@pytest.fixture
def junior_to_senior_ml_role(
    junior_ml_resume,
    ml_engineer_jd,
    partial_skill_alignment,
    partial_experience_alignment,
) -> Dict[str, Any]:
    """Scenario: Junior developer applying to senior ML role - expects gaps."""
    return {
        "resume": junior_ml_resume,
        "jd": ml_engineer_jd,
        "expected_skill_alignment": partial_skill_alignment,
        "expected_experience_alignment": partial_experience_alignment,
        "expected_ats_score_range": (0.45, 0.65),
        "description": "Junior developer with foundational skills applying to senior ML role",
    }


@pytest.fixture
def senior_to_senior_ml_role(
    senior_ml_resume,
    ml_engineer_jd,
    perfect_skill_alignment,
    perfect_experience_alignment,
) -> Dict[str, Any]:
    """Scenario: Senior ML engineer applying to senior ML role - excellent match."""
    return {
        "resume": senior_ml_resume,
        "jd": ml_engineer_jd,
        "expected_skill_alignment": perfect_skill_alignment,
        "expected_experience_alignment": perfect_experience_alignment,
        "expected_ats_score_range": (0.85, 1.0),
        "description": "Excellent match - senior ML engineer to senior ML role",
    }


@pytest.fixture
def fullstack_to_fullstack_role(
    fullstack_engineer_resume,
    fullstack_engineer_jd,
) -> Dict[str, Any]:
    """Scenario: Fullstack engineer to fullstack role.
    
    Note: Expected range adjusted for improved ATS formula with intrinsic experience scoring.
    """
    return {
        "resume": fullstack_engineer_resume,
        "jd": fullstack_engineer_jd,
        "expected_ats_score_range": (0.60, 0.95),
        "description": "Good match - fullstack engineer to fullstack role",
    }
