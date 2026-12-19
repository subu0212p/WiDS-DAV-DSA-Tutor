"""Task 1: cut articles into chunks (the bot's "index cards").

Level 1: chunk_fixed_size      -> the naive way (every N characters)
Level 2: split_into_sections   -> cut at headings, ignoring '#' inside code blocks,
                                  dropping noise sections like "Practice Problems"
Level 3: merge_small_sections, split_large_section -> keep chunk sizes sensible
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict

# Sections that are just link lists / noise and should not become chunks
NOISE_HEADINGS = ("practice problems", "problems", "other sources", "references", "related articles",
                  "related problems in online judges", "references, bibliography and other sources")


@dataclass
class Chunk:
    id: str          # unique and stable, e.g. "graph/dijkstra.md#2"
    doc: str         # which article, e.g. "graph/dijkstra.md"
    title: str       # article title, e.g. "Dijkstra Algorithm"
    section: str     # heading path inside the article, e.g. "Algorithm > Implementation"
    text: str        # the chunk's content
    metadata: dict = field(default_factory=dict)

    def index_text(self) -> str:
        """What we actually search over: title + section + text.
        Adding the title helps a chunk like "Implementation" be found for "dijkstra code"."""
        return f"{self.title} > {self.section}\n{self.text}" if self.section else f"{self.title}\n{self.text}"

    def to_dict(self) -> dict:
        return asdict(self)


# ----------------------------------------------------------------------------
# Helpers (given)
# ----------------------------------------------------------------------------
def strip_front_matter(markdown: str) -> str:
    """Remove the YAML block between '---' lines at the top of a file, if present."""
    if markdown.startswith("---"):
        end = markdown.find("\n---", 3)
        if end != -1:
            return markdown[end + 4:].lstrip("\n")
    return markdown


def get_title(markdown: str, default: str) -> str:
    """Return the text of the first '# ' heading, or `default`."""
    in_code = False
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("# "):
            return line[2:].strip()
    return default


def is_noise_heading(heading: str) -> bool:
    h = heading.strip().lower().rstrip(":").strip()
    h = h.replace("practise", "practice")
    return h in NOISE_HEADINGS


# ----------------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------------
def chunk_fixed_size(text: str, size: int = 1000, overlap: int = 100) -> list[str]:
    """Cut `text` into pieces of `size` characters. Each piece starts `size - overlap`
    characters after the previous one, so neighbouring pieces share `overlap` characters.

    chunk_fixed_size("abcdefghij", size=4, overlap=1) -> ["abcd", "defg", "ghij"]
    """
    # TODO (Task 1, Level 1)
    # Hint: step = size - overlap. Loop `start` over range(0, len(text), step) and take
    #       text[start:start + size]. Stop once a piece reaches the end of the text.
    step = size - overlap
    pieces = []
    for start in range(0, len(text), step):
        pieces.append(text[start:start + size])
        if start + size >= len(text):
            break
    return pieces


# ----------------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------------
def split_into_sections(markdown: str) -> list[tuple[str, str]]:
    """Split an article (front matter already removed) into (section_path, body) pairs.

    Rules:
    - A new section starts at a line beginning with '## ' or '### ' (NOT '# ', the title).
    - Lines inside code blocks (between ``` lines) are never headings, even if they start with '#'
      (C++ code has '#include'!).
    - section_path for '##' is the heading text, e.g. "Algorithm".
      For '###' it is "<parent ## heading> > <### heading>", e.g. "Algorithm > Implementation".
    - The text before the first '##' (the intro) gets section_path "Introduction".
    - The '# Title' line itself is not part of any body.
    - Sections whose own heading is noise (see is_noise_heading), and every '###' under a noise '##',
      are dropped.
    - Bodies are stripped of leading/trailing whitespace; sections with an empty body are dropped.
    """
    # TODO (Task 1, Level 2)
    # Suggested plan:
    #   sections = [("Introduction", [])]   # list of (path, list_of_lines)
    #   current_h2 = ""; in_code = False; skipping = False
    #   for line in markdown.splitlines():
    #       - if the line starts with ``` (after .strip()), flip in_code
    #       - outside code, skip the '# ' title line
    #       - outside code, a line starting with '## ' or '### ' starts a new section:
    #             work out its path, decide if it is noise, append (path, []) to sections
    #             (append a marker like ("__noise__", []) for noise so its lines go nowhere useful)
    #       - otherwise append the line to the LAST section's list of lines
    #   finally join each section's lines with "\n", strip, and keep non-noise, non-empty ones.
    sections = [("Introduction", [])]
    current_h2 = ""
    h2_is_noise = False
    in_code = False
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("# "):
            continue
        elif not in_code and line.startswith("## "):
            current_h2 = line[3:].strip()
            h2_is_noise = is_noise_heading(current_h2)
            sections.append(("__noise__" if h2_is_noise else current_h2, []))
            continue
        elif not in_code and line.startswith("### "):
            h3 = line[4:].strip()
            noise = h2_is_noise or is_noise_heading(h3)
            path = f"{current_h2} > {h3}" if current_h2 else h3
            sections.append(("__noise__" if noise else path, []))
            continue
        sections[-1][1].append(line)
    out = []
    for path, lines in sections:
        body = "\n".join(lines).strip()
        if path != "__noise__" and body:
            out.append((path, body))
    return out


# ----------------------------------------------------------------------------
# Level 3
# ----------------------------------------------------------------------------
def merge_small_sections(sections: list[tuple[str, str]], min_chars: int = 300) -> list[tuple[str, str]]:
    """Fix sections that are too small to be useful on their own.

    Walk through the sections in order, building a new list:
    - if a section's body is shorter than `min_chars`, glue it onto the previous one;
    - if the previous one is still shorter than `min_chars`, glue this one onto it
      (this handles a tiny first section, like a 1-line introduction).
    When gluing: paths are joined with ' + ' (e.g. "Introduction + Algorithm"),
    bodies are joined with a blank line ("\\n\\n").
    """
    # TODO (Task 1, Level 3)
    # Build a new list `merged` of [path, body] pairs (lists, so you can edit them).
    # For each (path, body): glue it onto merged[-1] if body is small OR merged[-1] is small,
    # otherwise start a new entry. Return a list of tuples.
    merged = []
    for path, body in sections:
        if merged and (len(body) < min_chars or len(merged[-1][1]) < min_chars):
            merged[-1][0] += " + " + path
            merged[-1][1] += "\n\n" + body
        else:
            merged.append([path, body])
    return [tuple(m) for m in merged]


def _blocks(body: str) -> list[str]:
    """Paragraphs separated by blank lines, but a ``` code block is always kept in one piece."""
    blocks, current, in_code = [], [], False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.strip() == "" and current:
            blocks.append("\n".join(current))
            current = []
        elif not (line.strip() == "" and not current):
            current.append(line)
    if current:
        blocks.append("\n".join(current))
    return blocks


def split_large_section(body: str, max_chars: int = 2500) -> list[str]:
    """Split a long body into parts of at most ~max_chars, cutting only between paragraphs
    (blank lines) and never inside a code block. A single paragraph/code block longer than
    max_chars stays whole. Parts are joined from paragraphs with a blank line between them."""
    # TODO (Task 1, Level 3)
    # Use the helper _blocks(body): it gives you paragraphs, with code blocks kept whole.
    # Add blocks to a `current` part until adding the next one would go over max_chars,
    # then start a new part.
    parts, current, current_len = [], [], 0
    for block in _blocks(body):
        extra = len(block) + (2 if current else 0)
        if current and current_len + extra > max_chars:
            parts.append("\n\n".join(current))
            current, current_len = [block], len(block)
        else:
            current.append(block)
            current_len += extra
    if current:
        parts.append("\n\n".join(current))
    return parts


# ----------------------------------------------------------------------------
# Putting it together (given; uses your functions above)
# ----------------------------------------------------------------------------
def chunk_article(markdown: str, doc: str, min_chars: int = 300, max_chars: int = 2500,
                  use_size_rules: bool = True) -> list[Chunk]:
    """Turn one markdown article into a list of Chunks."""
    markdown = strip_front_matter(markdown)
    title = get_title(markdown, default=doc)
    sections = split_into_sections(markdown)
    if use_size_rules:
        try:
            sections = merge_small_sections(sections, min_chars)
            sized = []
            for path, body in sections:
                parts = split_large_section(body, max_chars)
                for i, part in enumerate(parts):
                    sized.append((path if len(parts) == 1 else f"{path} (part {i + 1})", part))
            sections = sized
        except NotImplementedError:
            pass  # Level 3 not done yet: fine, just use the plain sections
    topic = doc.split("/")[0] if "/" in doc else "misc"
    return [
        Chunk(id=f"{doc}#{i}", doc=doc, title=title, section=path, text=body,
              metadata={"topic": topic, "chars": len(body)})
        for i, (path, body) in enumerate(sections)
    ]


def chunk_article_fixed(markdown: str, doc: str, size: int = 1000, overlap: int = 100) -> list[Chunk]:
    """The Level 1 baseline, packaged as Chunks so we can compare it in Task 4."""
    markdown = strip_front_matter(markdown)
    title = get_title(markdown, default=doc)
    topic = doc.split("/")[0] if "/" in doc else "misc"
    return [
        Chunk(id=f"{doc}#f{i}", doc=doc, title=title, section="", text=piece,
              metadata={"topic": topic, "chars": len(piece)})
        for i, piece in enumerate(chunk_fixed_size(markdown, size, overlap))
    ]
