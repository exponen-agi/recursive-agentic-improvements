"""Fails if a doc or skill uses an import path that the pinned framework version removed or deprecated.

Add a line to REMOVED when a framework release moves an import, so old snippets cannot come back.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES = sorted((ROOT / "docs").rglob("*.md")) + sorted((ROOT / ".claude" / "commands").glob("*.md"))

# old text -> what to use instead
REMOVED = {
    "from agno.embedder.": "from agno.knowledge.embedder.<provider> import ...  (Agno 2.0+)",
    "from agno.knowledge.pdf ": "from agno.knowledge.knowledge import Knowledge  (Agno 2.0+)",
    "from agno.knowledge.text ": "from agno.knowledge.knowledge import Knowledge  (Agno 2.0+)",
    "PDFKnowledgeBase": "Knowledge(...) + knowledge.insert(path=...)  (Agno 2.0+)",
    "import LongTermMemory": "from crewai import Memory  (one unified class)",
    "crewai.memory.storage.ltm_sqlite_storage": "Memory(storage=\"path/to/folder\")",
    "long_term_memory=LongTermMemory(": "memory=Memory(...)  (the old argument is ignored without an error)",
    "from langgraph.constants import Send": "from langgraph.types import Send  (LangGraph 1.0+)",
}


@pytest.mark.parametrize("path", FILES, ids=lambda p: str(p.relative_to(ROOT)))
def test_no_removed_imports(path):
    text = path.read_text(encoding="utf-8")
    found = [f"{old!r} -> use {new}" for old, new in REMOVED.items() if old in text]
    assert not found, f"{path.relative_to(ROOT)} uses removed APIs: {found}"
