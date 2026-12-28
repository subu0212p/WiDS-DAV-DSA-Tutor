"""Check whether a program is fast enough for a problem's biggest input.

Usage:
    python scripts/speed.py max-subarray-sum my_solution.py            # .py or .cpp
    python scripts/speed.py max-subarray-sum my_solution.py --claim "O(n)"
    python scripts/speed.py --bug mentors-11                           # an entry from the bug set
"""
import _path  # noqa: F401
import argparse
import time

from benchmark.validate_code_sets import BUG_SET_DIR, load_entries
from tutor.problems import load_problem
from tutor.tools.complexity import check_speed, describe_speed


def load_bug(bug_id):
    path = BUG_SET_DIR / f"{bug_id.rsplit('-', 1)[0]}.jsonl"
    for entry in (load_entries(path) if path.exists() else []):
        if entry.get("id") == bug_id:
            return entry
    raise SystemExit(f"No entry {bug_id}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("problem", nargs="?")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--bug")
    ap.add_argument("--claim", help='what the student thinks, for example "O(n log n)"')
    args = ap.parse_args()

    if args.bug:
        bug = load_bug(args.bug)
        problem_id, language = bug["problem"], bug["language"]
        code = bug.get("repaired_code") or bug["code"]
        print(f"{args.bug}: {bug['kind']}, {language}, {problem_id}\n  {bug['description']}\n")
    else:
        if not (args.problem and args.file):
            ap.error("give a problem and a file, or --bug ID")
        problem_id = args.problem
        language = "cpp" if args.file.endswith((".cpp", ".cc")) else "python"
        code = open(args.file, encoding="utf-8").read()

    problem = load_problem(problem_id)
    if not problem.max_n:
        raise SystemExit(f"{problem_id} has an input size with two parts, so it can't be timed this way.")
    start = time.perf_counter()
    r = check_speed(code, language, problem, claim=args.claim)
    print("        n    seconds (fastest of 3)")
    for n, t in r["points"]:
        print(f"{n:>9}    {t:.3f}")
    if r["stopped_at"]:
        print(f"{r['stopped_at']:>9}    did not finish in {2 * r['limit']:g} s")
    slope = "none (runs too short)" if r["slope"] is None else f"{r['slope']:.2f}"
    growth = "see below" if r["slope"] is None and r["stopped_at"] else r["growth"]
    print(f"\nslope: {slope}   growth: {growth}   needed: {r['needed']}")
    print(f"verdict: {r['verdict'].upper()}   ({time.perf_counter() - start:.0f} s)\n")
    print(describe_speed(r, problem.max_n, args.claim))


if __name__ == "__main__":
    main()
