"""The pattern notes (patterns/*.md) as search chunks, one chunk per '## ' section. Given.

CP-Algorithms explains algorithms well, but it has little on interview patterns like sliding
window or backtracking, and nothing on C++ overflow. The mentors wrote short notes for those,
so the notes search (Task 5) can find them too.
"""
from __future__ import annotations

from tutor import config
from tutor.retrieval.chunker import Chunk

PATTERNS_DIR = config.ROOT / "patterns"


def load_pattern_chunks() -> list[Chunk]:
    chunks = []
    for path in sorted(PATTERNS_DIR.glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        title, section, lines = path.stem, "Introduction", []
        parts = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                parts.append((section, "\n".join(lines).strip()))
                section, lines = line[3:].strip(), []
            else:
                lines.append(line)
        parts.append((section, "\n".join(lines).strip()))
        for i, (sec, body) in enumerate(p for p in parts if p[1]):
            chunks.append(Chunk(id=f"patterns/{path.name}#{i}", doc=f"patterns/{path.name}",
                                title=title, section=sec, text=body, metadata={"topic": "patterns"}))
    return chunks
