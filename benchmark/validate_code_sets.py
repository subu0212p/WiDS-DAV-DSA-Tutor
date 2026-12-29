"""The bug-set checker (Task 2). It proves that every entry in a bug-set file is honest.

Usage:
    python benchmark/validate_code_sets.py bug_set/yourname.jsonl     # one file
    python benchmark/validate_code_sets.py                            # every file in bug_set/

What it checks, for each entry:
  1. the fields are there and use known values                  (check_fields, given)
  2. the entry really is what it says it is                     (check_entry, YOU write the 4 parts)
       logic             the code gives a wrong answer (or crashes) on failing_input
       syntax_and_logic  the code does not compile; the repaired copy changed only the flagged
                         lines, compiles, and is still wrong on failing_input
       slow              the code goes over the time limit on a big input, the reference does not,
                         and the code still gives right answers on small inputs
       correct           the code gives the same answers as the reference on the samples and on
                         20 random inputs
And for each file:
  3. the mix rules: 3 logic bugs of different bug types and 1 correct (mandatory), plus at
     most 1 syntax_and_logic and 1 slow (optional)              (check_mix, given)

It uses your Task 1 sandbox (run_code, check_syntax, verify_repair), so finish Task 1 first.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tutor.problems import Problem, list_problems, load_problem  # noqa: E402
from tutor.tools.sandbox import check_syntax, run_code, verify_repair  # noqa: E402

BUG_SET_DIR = ROOT / "benchmark" / "bug_set"

LANGUAGES = {"python", "cpp"}
KINDS = {"logic", "syntax_and_logic", "slow", "correct"}
# The 7 kinds of doubt we found in the student SOPs.
DOUBT_TYPES = {
    "fails_hidden_test",      # passes the samples, fails a hidden test
    "approach",               # the idea itself is wrong (for example greedy where DP is needed)
    "too_slow",               # Time Limit Exceeded
    "why_it_works",           # the code is right, the student does not see why
    "recursion_or_pointers",  # confused by recursion, pointers or indices
    "crash",                  # runtime error
    "wants_hints",            # asks for a hint, not the answer
}
# The kind of mistake, for logic and syntax_and_logic entries.
BUG_TYPES = {"off_by_one", "wrong_comparison", "wrong_init", "wrong_base_case",
             "missing_edge_case", "overflow", "wrong_update", "wrong_approach", "other"}

TIME_LIMIT = 2.0          # seconds, for every run in this checker
RANDOM_TESTS = 20         # random inputs for "correct" entries
SMALL_TESTS = 5           # random inputs to check that a "slow" entry still gives right answers


# ----------------------------------------------------------------------------
# Given helpers
# ----------------------------------------------------------------------------
def load_entries(path: str | Path) -> list[dict]:
    entries = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if line.strip():
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError as e:
                    raise ValueError(f"{path}, line {number}: not valid JSON ({e})") from None
    return entries


def outputs_match(a: str, b: str) -> bool:
    """Compare two outputs word by word, ignoring spaces and blank lines."""
    return a.split() == b.split()


def reference_output(problem: Problem, input_text: str) -> str | None:
    """What the reference solution (problems/<id>/correct.py) prints, or None if it fails.
    If the reference fails, the input does not follow the problem's rules."""
    r = run_code(problem.correct, "python", input_text, time_limit=TIME_LIMIT)
    return r.stdout if r.verdict == "OK" else None


def random_inputs(problem: Problem, count: int, seed: int = 0, max_n: int = 8) -> list[str]:
    """`count` small random inputs from the problem's generator, always the same for a seed."""
    rng = random.Random(seed)
    return [problem.gen.format_input(problem.gen.generate(rng, 1 + t * max_n // max(1, count)))
            for t in range(count)]


def big_input(problem: Problem, n: int, seed: int = 0) -> str:
    """One big random input of size about n (what n means depends on the problem's gen.py)."""
    return problem.gen.format_input(problem.gen.generate(random.Random(seed), n))


def check_fields(entry: dict) -> list[str]:
    """Problems with the entry's fields. [] means the fields are fine."""
    problems = []
    for field in ("id", "author", "problem", "language", "kind", "doubt_type",
                  "description", "question", "code"):
        if not isinstance(entry.get(field), str) or not entry.get(field).strip():
            problems.append(f"missing field '{field}'")
    if problems:
        return problems
    if entry["problem"] not in list_problems():
        problems.append(f"unknown problem '{entry['problem']}'")
    if entry["language"] not in LANGUAGES:
        problems.append(f"language must be one of {sorted(LANGUAGES)}")
    if entry["kind"] not in KINDS:
        problems.append(f"kind must be one of {sorted(KINDS)}")
    if entry["doubt_type"] not in DOUBT_TYPES:
        problems.append(f"doubt_type must be one of {sorted(DOUBT_TYPES)}")
    kind = entry["kind"]
    if kind in ("logic", "syntax_and_logic"):
        if entry.get("bug_type") not in BUG_TYPES:
            problems.append(f"bug_type must be one of {sorted(BUG_TYPES)}")
        if not isinstance(entry.get("failing_input"), str) or not entry["failing_input"].strip():
            problems.append("missing field 'failing_input'")
    if kind == "syntax_and_logic":
        if not isinstance(entry.get("repaired_code"), str):
            problems.append("missing field 'repaired_code'")
        lines = entry.get("syntax_lines")
        if not (isinstance(lines, list) and lines and all(isinstance(x, int) for x in lines)):
            problems.append("syntax_lines must be a list of line numbers, for example [7]")
    if kind == "slow" and not (isinstance(entry.get("big_n"), int) and entry["big_n"] > 0):
        problems.append("slow entries need 'big_n', a positive whole number")
    return problems


# ----------------------------------------------------------------------------
# You write: the four checks, one per kind of entry
# Each returns a list of problems in plain words. An empty list means the entry is honest.
# ----------------------------------------------------------------------------
def check_logic(entry: dict, problem: Problem) -> list[str]:
    """A logic entry must really be wrong on its failing_input.

    1. expected = reference_output(problem, entry["failing_input"]).
       If it is None -> ["failing_input does not follow the problem's input rules"]
    2. r = run_code(entry["code"], entry["language"], entry["failing_input"], time_limit=TIME_LIMIT)
    3. If r.verdict == "CE" -> ["the code does not compile (use kind syntax_and_logic)"]
    4. If r.verdict == "OK" and outputs_match(r.stdout, expected)
       -> ["the code gives the right answer on failing_input, so it does not show the bug"]
    5. Otherwise [] (a wrong answer, a crash or a timeout all show the bug).
    """
    text = entry["failing_input"]
    expected = reference_output(problem, text)
    if expected is None:
        return ["failing_input does not follow the problem's input rules"]
    r = run_code(entry["code"], entry["language"], text, time_limit=TIME_LIMIT)
    if r.verdict == "CE":
        return ["the code does not compile (use kind syntax_and_logic)"]
    if r.verdict == "OK" and outputs_match(r.stdout, expected):
        return ["the code gives the right answer on failing_input, so it does not show the bug"]
    return []


def check_syntax_and_logic(entry: dict, problem: Problem) -> list[str]:
    """The code must not compile, and the repaired copy must show a real logic bug.

    1. If check_syntax(entry["code"], entry["language"]) is empty
       -> ["the code compiles, so it has no syntax problem (use kind logic)"]
    2. ok, reason = verify_repair(entry["code"], entry["repaired_code"], entry["syntax_lines"],
                                  entry["language"])
       If not ok -> [f"the repaired copy is not a fair repair: {reason}"]
    3. The repaired copy must still be wrong: return check_logic on a copy of the entry whose
       "code" is the repaired code.  Tip: {**entry, "code": entry["repaired_code"]}
    """
    # OPTIONAL (Task 2, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return ["not checked: check_syntax_and_logic is optional and not written yet"]


def check_slow(entry: dict, problem: Problem) -> list[str]:
    """A slow entry gives right answers but is too slow on a big input.

    1. For each text in random_inputs(problem, SMALL_TESTS): the code must print the same as
       reference_output. On the first mismatch (or a verdict that is not OK)
       -> ["the code gives a wrong answer on a small input, so it is a logic bug, not only slow"]
    2. big = big_input(problem, entry["big_n"])
       The reference must finish: run_code(problem.correct, "python", big, TIME_LIMIT) is "OK",
       otherwise -> ["big_n is too big: even the reference is too slow"]
    3. The code must be stopped: run_code(entry["code"], entry["language"], big, TIME_LIMIT)
       must give "TLE", otherwise -> ["the code finished within the time limit; make big_n bigger"]
    4. Otherwise [].
    """
    # OPTIONAL (Task 2, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return ["not checked: check_slow is optional and not written yet"]


def check_correct(entry: dict, problem: Problem) -> list[str]:
    """A correct entry must agree with the reference everywhere we look.

    Inputs to try: the sample inputs ([s["input"] for s in problem.samples]) followed by
    random_inputs(problem, RANDOM_TESTS).
    On the first input where the verdict is not OK or the output differs from reference_output
    -> [f"the code is wrong on this input:\\n{text}"]   (the input helps the author fix it)
    Otherwise [].
    """
    # TODO (Task 2)
    inputs = [s["input"] for s in problem.samples] + random_inputs(problem, RANDOM_TESTS)
    for text in inputs:
        expected = reference_output(problem, text)
        r = run_code(entry["code"], entry["language"], text, time_limit=TIME_LIMIT)
        if r.verdict != "OK" or expected is None or not outputs_match(r.stdout, expected):
            return [f"the code is wrong on this input:\n{text}"]
    return []


# ----------------------------------------------------------------------------
# Given: putting it together
# ----------------------------------------------------------------------------
CHECKS = {"logic": check_logic, "syntax_and_logic": check_syntax_and_logic,
          "slow": check_slow, "correct": check_correct}


def check_entry(entry: dict) -> list[str]:
    """All problems with one entry: first the fields, then the check for its kind."""
    problems = check_fields(entry)
    if problems:
        return problems
    return CHECKS[entry["kind"]](entry, load_problem(entry["problem"]))


def check_mix(entries: list[dict]) -> list[str]:
    """The mix rules for one student's file (the mentors' file is not checked).
    Mandatory: 3 logic entries (3 different bug types) and 1 correct entry.
    Optional: at most 1 syntax_and_logic entry and at most 1 slow entry (4 to 6 entries in all)."""
    problems = []
    kinds = [e.get("kind") for e in entries]
    if not 4 <= len(entries) <= 6:
        problems.append(f"the file should have 4 entries (up to 6 with the optional ones), it has {len(entries)}")
    logic_types = {e.get("bug_type") for e in entries if e.get("kind") == "logic"}
    if kinds.count("logic") != 3:
        problems.append(f"need 3 logic entries, found {kinds.count('logic')}")
    elif len(logic_types) < 3:
        problems.append("the 3 logic entries must have 3 different bug types")
    if kinds.count("correct") != 1:
        problems.append(f"need 1 correct entry, found {kinds.count('correct')}")
    for kind in ("syntax_and_logic", "slow"):
        if kinds.count(kind) > 1:
            problems.append(f"at most 1 {kind} entry (it is optional), found {kinds.count(kind)}")
    ids = [e.get("id") for e in entries]
    if len(set(ids)) != len(ids):
        problems.append("two entries have the same id")
    return problems


def check_file(path: Path) -> int:
    """Check one file and print a report. Returns the number of problems found."""
    print(f"\n== {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    try:
        entries = load_entries(path)
    except ValueError as e:
        print(f"  {e}")
        return 1
    total = 0
    for entry in entries:
        try:
            problems = check_entry(entry)
        except NotImplementedError:
            print("  The checks are not written yet (Task 2).")
            return 1
        name = f"{entry.get('id', '?')} ({entry.get('kind', '?')}, {entry.get('language', '?')})"
        if problems:
            total += len(problems)
            print(f"  PROBLEM  {name}")
            for p in problems:
                print("           " + p.replace("\n", "\n           "))
        else:
            print(f"  ok       {name}")
    if path.stem != "mentors":
        mix = check_mix(entries)
        total += len(mix)
        print("  Mix rules: " + ("ok" if not mix else "; ".join(mix)))
    return total


def main():
    args = sys.argv[1:]
    if args:
        paths = [Path(a) if Path(a).exists() else ROOT / "benchmark" / a for a in args]
    else:
        paths = sorted(BUG_SET_DIR.glob("*.jsonl"))
    total = sum(check_file(p) for p in paths)
    print("\nAll good." if total == 0 else f"\n{total} problem(s) found.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
