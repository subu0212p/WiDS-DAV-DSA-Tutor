"""Stress-test a program against a problem's brute force and print the smallest failing input.

Usage:
    python scripts/stress.py max-subarray-sum my_solution.py       # .py or .cpp
    python scripts/stress.py max-subarray-sum my_solution.py --seed 3
    python scripts/stress.py --bug mentors-01                      # an entry from the bug set
    python scripts/stress.py --list                                # all problems in problems/
"""
import _path  # noqa: F401
import argparse
import time

from benchmark.validate_code_sets import BUG_SET_DIR, load_entries
from tutor.problems import list_problems, load_problem
from tutor.tools.stress import (MAX_TESTS, TIME_BUDGET, case_size, find_counterexample,
                                get_brute, is_leetcode, wrap_leetcode)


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
    ap.add_argument("--tests", type=int, default=MAX_TESTS)
    ap.add_argument("--seconds", type=float, default=TIME_BUDGET)
    ap.add_argument("--max-n", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        for p in list_problems():
            print(f"{p:22s} {load_problem(p).title}")
        return
    if args.bug:
        bug = load_bug(args.bug)
        problem_id, language = bug["problem"], bug["language"]
        code = bug.get("repaired_code") or bug["code"]   # syntax_and_logic: test the repaired copy
        print(f"{args.bug}: {bug['kind']}, {language}, {problem_id}\n  {bug['description']}\n")
    else:
        if not (args.problem and args.file):
            ap.error("give a problem and a file, or --bug ID, or --list")
        problem_id = args.problem
        language = "cpp" if args.file.endswith((".cpp", ".cc")) else "python"
        code = open(args.file, encoding="utf-8").read()
        if language == "python" and is_leetcode(code):
            code = wrap_leetcode(code)
            print("(LeetCode format: wrapped into a stdin/stdout program)")

    problem = load_problem(problem_id)
    brute = get_brute(problem)
    start = time.perf_counter()
    cex = find_counterexample(code, language, brute, problem.gen, n_tests=args.tests,
                              max_n=args.max_n, seed=args.seed, time_budget=args.seconds)
    took = time.perf_counter() - start
    if cex is None:
        print(f"No failing input found ({took:.1f} s). That is evidence, not proof!")
        return
    print(f"Found by {cex.found_by} after {cex.tests_run} test(s), shrunk {cex.shrink_steps} "
          f"time(s), size {case_size(cex.case)}, {took:.1f} s\n")
    print(cex.describe())


if __name__ == "__main__":
    main()
