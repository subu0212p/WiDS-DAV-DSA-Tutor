"""Print one bug-set entry in a readable way (the code with line numbers, the input, and so on).

Usage:
    python scripts/show_entry.py mentors-01
    python scripts/show_entry.py yourname-03
"""
import _path  # noqa: F401
import sys

from benchmark.validate_code_sets import BUG_SET_DIR, load_entries


def show(entry):
    for key in ("id", "problem", "language", "kind", "doubt_type", "bug_type", "big_n",
                "syntax_lines", "description", "question"):
        if key in entry:
            print(f"{key:>13}: {entry[key]}")
    print("\n--- code ---")
    for number, line in enumerate(entry["code"].splitlines(), 1):
        print(f"{number:3}  {line}")
    if "failing_input" in entry:
        print("\n--- failing input ---")
        print(entry["failing_input"], end="")


if len(sys.argv) != 2:
    sys.exit(__doc__)
author = sys.argv[1].rsplit("-", 1)[0]
path = BUG_SET_DIR / f"{author}.jsonl"
matches = [e for e in load_entries(path) if e.get("id") == sys.argv[1]] if path.exists() else []
if not matches:
    sys.exit(f"No entry {sys.argv[1]} in {path.name}")
show(matches[0])
