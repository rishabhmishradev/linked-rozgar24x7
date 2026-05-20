from app.llm_engine.latex_renderer import (
    LATEX_TEMPLATE,
    fill_latex_template,
    render_certifications,
    render_experience,
    render_projects,
    render_skills,
)


def test_render_projects_uses_right_column_duration() -> None:
    block = render_projects(
        [
            {
                "name": "Feb 2025 - Apr 2025 HealthBridge",
                "bullets": ["Built full-stack booking system"],
                "technologies": ["Python", "React"],
            }
        ]
    )

    assert "\\makebox[\\textwidth][s]" in block
    assert "\\textbf{HealthBridge}" in block
    assert "\\hfill" in block
    assert "\\textbf{Feb 2025 - Apr 2025}" in block


def test_render_experience_without_company_or_duration_skips_empty_header_row() -> None:
    block = render_experience(
        [
            {
                "title": "Professional Experience",
                "company": "",
                "duration": "",
                "location": "",
                "bullets": ["Built responsive healthcare workflow platform"],
            }
        ]
    )

    assert "\\entryheader" not in block
    assert "\\textbf{Professional Experience}" in block


def test_render_experience_normalizes_malformed_month_duration() -> None:
    block = render_experience(
        [
            {
                "title": "Principal Data Scientist",
                "company": "Lovush Enterprises",
                "duration": "Oc - ber 2017 Present",
                "location": "",
                "bullets": ["Built ETL workflows and reduced processing time by 35%"],
            }
        ]
    )

    assert "October 2017 - Present" in block


def test_fill_latex_template_omits_experience_section_when_block_empty() -> None:
    latex = fill_latex_template(
        LATEX_TEMPLATE,
        sections={
            "experience_block": "",
            "projects_block": "Project X\\n- Built feature",
            "education_block": "B.Tech in Computer Science",
            "skills_block": "Programming Languages: Python",
            "certifications_block": "",
            "other_block": "",
        },
        resume_data={
            "name": "Candidate",
            "contact": {
                "email": "",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
        },
    )

    assert "\\section{Experience}" not in latex


def test_render_skills_keeps_each_category_on_new_line() -> None:
    block = render_skills(
        {
            "programming_languages": ["Python", "SQL"],
            "data_science": ["Machine Learning", "Pandas"],
            "data_visualization": ["Power BI"],
            "databases": ["MongoDB"],
            "tools": ["Git", "AWS"],
        }
    )

    assert "\\textbf{Programming Languages:}" in block
    assert "\\textbf{Data Science:}" in block
    assert "\\textbf{Tools:}" in block
    assert "\\\\" in block


def test_render_skills_filters_category_noise_from_tools() -> None:
    block = render_skills(
        {
            "programming_languages": ["Python", "SQL"],
            "data_science": ["Data Science: Machine Learning", "Pandas"],
            "data_visualization": ["Power BI"],
            "databases": ["MongoDB"],
            "tools": [
                "Programming Languages",
                "Python",
                "SQL",
                "Tools",
                "Git",
                "AWS",
            ],
        }
    )

    assert "\\textbf{Tools:} Git, AWS" in block
    assert "\\textbf{Tools:} Programming Languages" not in block


def test_render_certifications_outputs_itemize_list() -> None:
    block = render_certifications(
        [
            "Applied Machine Learning in Python - Coursera - 2024",
            "Cloud Automation - NPTEL - 2024",
        ]
    )

    assert "\\begin{itemize}[noitemsep, topsep=0pt]" in block
    assert "\\item Applied Machine Learning in Python - Coursera - 2024" in block
    assert "\\item Cloud Automation - NPTEL - 2024" in block
    assert "\\end{itemize}" in block


def test_fill_latex_template_splits_inline_skills_categories() -> None:
    latex = fill_latex_template(
        LATEX_TEMPLATE,
        sections={
            "experience_block": "",
            "projects_block": "",
            "education_block": "B.Tech",
            "skills_block": "Programming Languages: Python, SQL Data Science: ML Data Visualization: Power BI Tools: Git",
            "certifications_block": "",
            "other_block": "",
        },
        resume_data={
            "name": "Candidate",
            "contact": {
                "email": "",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
        },
    )

    assert "Programming Languages:" in latex
    assert "Data Science:" in latex
    assert "Data Visualization:" in latex
    assert "Tools:" in latex


def test_fill_latex_template_cleans_certification_artifacts() -> None:
    latex = fill_latex_template(
        LATEX_TEMPLATE,
        sections={
            "experience_block": "",
            "projects_block": "",
            "education_block": "B.Tech",
            "skills_block": "",
            "certifications_block": "Applied ML - 2024\\{\\} Cloud Automation - 2024",
            "other_block": "",
        },
        resume_data={
            "name": "Candidate",
            "contact": {
                "email": "",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
        },
    )

    assert "\\section{Certifications}" in latex
    assert "\\item Applied ML - 2024 Cloud Automation - 2024" in latex


def test_render_certifications_cleans_escape_artifacts() -> None:
    block = render_certifications([
        r"TensorFlow Developer Certificate - Google - Active\{\}",
        "Cloud Automation - NPTEL - 2024",
    ])

    assert "\\item TensorFlow Developer Certificate - Google - Active" in block
    assert "textbackslash" not in block


def test_fill_latex_template_splits_multi_entry_education_line() -> None:
    latex = fill_latex_template(
        LATEX_TEMPLATE,
        sections={
            "experience_block": "",
            "projects_block": "",
            "education_block": (
                "McCombs School of Business 07/2020 - 12/2021 "
                "Bachelor of Science in Computer Application Guru Nanak Khalsa College 07/2021 - 04/2025"
            ),
            "skills_block": "",
            "certifications_block": "",
            "other_block": "",
        },
        resume_data={
            "name": "Candidate",
            "contact": {
                "email": "",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
        },
    )

    assert "07/2020 - 12/2021" in latex
    assert "07/2021 - 04/2025" in latex
    assert latex.count("\\hfill\\textbf{") >= 2


def test_fill_latex_template_left_aligns_degree_when_only_secondary_line_value_exists() -> None:
    latex = fill_latex_template(
        LATEX_TEMPLATE,
        sections={
            "experience_block": "",
            "projects_block": "",
            "education_block": "Vellore Institute of Technology, Bhopal\n09/2023 - 05/2027\nBachelor of Technology, Computer Science",
            "skills_block": "",
            "certifications_block": "",
            "other_block": "",
        },
        resume_data={
            "name": "Candidate",
            "contact": {
                "email": "",
                "phone": "",
                "linkedin": "",
                "github": "",
                "location": "",
            },
        },
    )

    assert "Bachelor of Technology, Computer Science" in latex
    assert "\\noindent\\hfill Bachelor of Technology, Computer Science\\\\" not in latex
