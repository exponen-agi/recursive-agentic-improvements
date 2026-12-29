"""Framework versions live only in tests/*/pyproject.toml. The docs tables link there instead of repeating them."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FRAMEWORKS = {  # tests/ folder -> (docs label, PyPI package)
    "agno": ("Agno", "agno"),
    "crewai": ("CrewAI", "crewai"),
    "langgraph": ("LangGraph", "langgraph"),
    "google_adk": ("Google ADK", "google-adk"),
}


@pytest.mark.parametrize("folder", FRAMEWORKS)
def test_framework_is_pinned(folder):
    text = (ROOT / "tests" / folder / "pyproject.toml").read_text(encoding="utf-8")
    assert re.search(rf'"{FRAMEWORKS[folder][1]}==\d[^"]*"', text), f"pin {folder} with =="


@pytest.mark.parametrize("doc", ["README.md", "CLAUDE.md", "tests/README.md"])
@pytest.mark.parametrize("folder", FRAMEWORKS)
def test_docs_table_links_to_pin(doc, folder):
    label = FRAMEWORKS[folder][0]
    path = ROOT / doc
    row = re.search(rf"^\| (?:\*\*)?{label}(?:\*\*)? \| \[see pin\]\(([^)]+)\) \|", path.read_text(encoding="utf-8"), re.M)
    assert row, f"{doc}: the {label} row must link to the pin, not repeat the version number"
    assert (path.parent / row.group(1)).resolve() == ROOT / "tests" / folder / "pyproject.toml"
