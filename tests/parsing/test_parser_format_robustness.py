from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from app.parsing.layout_preprocessor import detect_layout_complexity
from app.parsing.pdf_extractor import Token, TokenLine
from app.parsing.section_segmenter import match_section_alias, sort_reading_order
from app.parsing.text_extractor import _extract_text_from_docx, _clean_unicode_artifacts


def _line(text: str, x0: float, y0: float, size: float = 10.0) -> TokenLine:
    tokens = [
        Token(
            text=text,
            bbox=(x0, y0, x0 + 120.0, y0 + size),
            font_size=size,
            page=0,
            flags=0,
        )
    ]
    return TokenLine(tokens=tokens, page=0)


def test_detect_layout_complexity_short_sidebar_resume() -> None:
    lines: list[TokenLine] = []
    for idx in range(12):
        lines.append(_line(f"left-{idx}", x0=52.0, y0=50.0 + idx * 12.0))
    for idx in range(4):
        lines.append(_line(f"right-{idx}", x0=360.0, y0=60.0 + idx * 14.0))

    complexity = detect_layout_complexity(lines, page_width=612.0)
    assert complexity == "complex"


def test_sort_reading_order_handles_short_right_column() -> None:
    lines = [
        _line("EXPERIENCE", x0=360.0, y0=100.0, size=13.0),
        _line("SKILLS", x0=50.0, y0=100.0, size=13.0),
        _line("Role details", x0=360.0, y0=118.0),
        _line("Python, SQL", x0=50.0, y0=118.0),
        _line("More role details", x0=360.0, y0=132.0),
        _line("AWS, Docker", x0=50.0, y0=132.0),
    ]

    ordered = sort_reading_order(lines, page_width=612.0)
    texts = [line.text for line in ordered]

    assert texts.index("SKILLS") < texts.index("EXPERIENCE")


def test_match_section_alias_with_decorative_heading_wrappers() -> None:
    assert match_section_alias("*** EXPERIENCE ***") == "experience"
    assert match_section_alias("[ TECHNICAL SKILLS ]") == "skills"
    assert match_section_alias(":: EDUCATION ::") == "education"


def test_match_section_alias_avoids_false_positive_content_lines() -> None:
    assert match_section_alias("Shwetansh Welfare and Educational Trust") is None
    assert match_section_alias("Research Project - IEEE Conference Publication") is None


def test_extract_text_from_docx_includes_tables_headers_and_footers(monkeypatch) -> None:
    class FakeParagraph:
        def __init__(self, text: str):
            self.text = text

    class FakeCell:
        def __init__(self, paragraphs: list[str]):
            self.paragraphs = [FakeParagraph(value) for value in paragraphs]
            self.tables: list[object] = []
            self._tc = object()

    class FakeRow:
        def __init__(self, cells: list[FakeCell]):
            self.cells = cells

    class FakeTable:
        def __init__(self, rows: list[FakeRow]):
            self.rows = rows

    class FakeHeaderFooter:
        def __init__(self, paragraphs: list[str], tables: list[FakeTable]):
            self.paragraphs = [FakeParagraph(value) for value in paragraphs]
            self.tables = tables

    class FakeSection:
        def __init__(self, header: FakeHeaderFooter, footer: FakeHeaderFooter):
            self.header = header
            self.footer = footer

    class FakeDocument:
        def __init__(self):
            self.paragraphs = [FakeParagraph("Body Intro")]
            self.tables = [
                FakeTable([
                    FakeRow([FakeCell(["Core Skills"]), FakeCell(["Python | FastAPI"])])
                ])
            ]
            self.sections = [
                FakeSection(
                    header=FakeHeaderFooter(["John Doe"], []),
                    footer=FakeHeaderFooter(["linkedin.com/in/johndoe"], []),
                )
            ]

    fake_docx_module = SimpleNamespace(Document=lambda _path: FakeDocument())

    def _fake_import_module(name: str):
        if name == "docx":
            return fake_docx_module
        raise ImportError(name)

    monkeypatch.setattr("app.parsing.text_extractor.importlib.import_module", _fake_import_module)

    text = _extract_text_from_docx(Path("dummy.docx"))

    assert "Body Intro" in text
    assert "Core Skills" in text
    assert "Python | FastAPI" in text
    assert "John Doe" in text
    assert "linkedin.com/in/johndoe" in text


def test_clean_unicode_artifacts_removes_private_glyphs_and_ligatures() -> None:
    raw = "\ue0b0 John\ufb01 Doe\ufb02"
    cleaned = _clean_unicode_artifacts(raw)
    assert "\ue0b0" not in cleaned
    assert "fi" in cleaned
    assert "fl" in cleaned
