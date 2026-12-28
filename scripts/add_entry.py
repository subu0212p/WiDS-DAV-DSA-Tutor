"""Add one entry to your bug-set file, then check it straight away.

Writing code inside JSON by hand is painful (every new line becomes \\n), so this script does it.

Examples:
  # a logic bug
  python scripts/add_entry.py --author yourname --file my_bug.py --problem max-subarray-sum \\
      --kind logic --bug-type wrong_init --doubt fails_hidden_test --input-file fails.txt \\
      --description "best starts at 0, so all-negative arrays give 0" \\
      --question "Passes the samples but fails a hidden test. Why?"

  # a syntax error plus a logic bug: also give the repaired copy and the broken line numbers
  python scripts/add_entry.py ... --kind syntax_and_logic --repaired my_bug_fixed_syntax.py --lines 6

  # a slow solution: give the size of the big input (see scripts/make_big_input.py)
  python scripts/add_entry.py ... --kind slow --doubt too_slow --big-n 20000

  # a correct solution
  python scripts/add_entry.py ... --kind correct --doubt why_it_works

The language comes from the file ending (.py or .cpp). The id is made for you (yourname-01, -02, ...).
"""
import _path  # noqa: F401
import argparse
import json
import sys

from benchmark.validate_code_sets import (BUG_SET_DIR, BUG_TYPES, DOUBT_TYPES, KINDS,
                                          check_entry, load_entries)


def main():
    ap = argparse.ArgumentParser(description="Add one entry to benchmark/bug_set/<author>.jsonl")
    ap.add_argument("--author", required=True, help="your GitHub username")
    ap.add_argument("--file", required=True, help="the program (.py or .cpp)")
    ap.add_argument("--problem", required=True, help="a folder name from problems/")
    ap.add_argument("--kind", required=True, choices=sorted(KINDS))
    ap.add_argument("--doubt", required=True, choices=sorted(DOUBT_TYPES), help="the doubt type")
    ap.add_argument("--description", required=True, help="one sentence, in your own words")
    ap.add_argument("--question", required=True, help="what the student would ask the tutor")
    ap.add_argument("--bug-type", choices=sorted(BUG_TYPES), help="logic and syntax_and_logic")
    ap.add_argument("--input-file", help="the input that shows the bug (logic, syntax_and_logic)")
    ap.add_argument("--repaired", help="the copy with only the syntax fixed (syntax_and_logic)")
    ap.add_argument("--lines", type=int, nargs="+", help="the broken line numbers (syntax_and_logic)")
    ap.add_argument("--big-n", type=int, help="the size of the big input (slow)")
    ap.add_argument("--no-check", action="store_true", help="save without checking")
    args = ap.parse_args()

    path = BUG_SET_DIR / f"{args.author}.jsonl"
    existing = load_entries(path) if path.exists() else []
    entry = {
        "id": f"{args.author}-{len(existing) + 1:02d}",
        "author": args.author,
        "problem": args.problem,
        "language": "cpp" if args.file.endswith((".cpp", ".cc")) else "python",
        "kind": args.kind,
        "doubt_type": args.doubt,
        "description": args.description,
        "question": args.question,
    }
    if args.bug_type:
        entry["bug_type"] = args.bug_type
    if args.input_file:
        entry["failing_input"] = open(args.input_file, encoding="utf-8").read()
    if args.lines:
        entry["syntax_lines"] = args.lines
    if args.repaired:
        entry["repaired_code"] = open(args.repaired, encoding="utf-8").read()
    if args.big_n:
        entry["big_n"] = args.big_n
    entry["code"] = open(args.file, encoding="utf-8").read()

    if not args.no_check:
        print("Checking the entry (this runs the code, it can take a few seconds)...")
        try:
            problems = check_entry(entry)
        except NotImplementedError:
            problems = []
            print("The checker is not written yet (Task 2, Part A), so the entry is saved unchecked.")
        if problems:
            print("NOT saved. Problems:")
            for p in problems:
                print("  - " + p)
            sys.exit(1)

    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Saved {entry['id']} to {path.relative_to(BUG_SET_DIR.parent.parent)}")


if __name__ == "__main__":
    main()
