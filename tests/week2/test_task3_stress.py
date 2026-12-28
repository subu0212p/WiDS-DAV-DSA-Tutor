"""Task 3: the stress tester. These tests really run programs, so they take a minute or two.
Run them with:   pytest tests/week2/test_task3_stress.py -v
They use your Task 1 sandbox. None of them needs Ollama (a fake LLM is used)."""
import dataclasses
import json
import time
from types import SimpleNamespace

import pytest

from benchmark.validate_code_sets import BUG_SET_DIR, load_entries
from tutor.problems import load_problem
from tutor.tools.sandbox import cpp_available, run_code
from tutor.tools.stress import (BruteForceError, accept_brute, big_values_test, case_size,
                                find_counterexample, get_brute, shrink, stress_test,
                                wrap_leetcode)

CPP = pytest.mark.skipif(not cpp_available(), reason="g++ is not installed (see the setup guide)")
MENTORS = {e["id"]: e for e in load_entries(BUG_SET_DIR / "mentors.jsonl")}
MAX_SUB = load_problem("max-subarray-sum")
KADANE_SKIP = MENTORS["mentors-01"]["code"]     # loses the first number when the best subarray starts there


# ---------------- stress_test ----------------
def test_stress_test_finds_the_bug_and_counts_the_tests():
    cex = stress_test(KADANE_SKIP, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=100)
    assert cex is not None and cex.tests_run >= 1
    assert len(cex.case) >= 2 and cex.case[0] > 0  # the best subarray must start with a positive first number
    assert cex.expected.split() != cex.got.split()


def test_stress_test_returns_None_for_correct_code():
    assert stress_test(MAX_SUB.correct, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=60) is None


def test_stress_test_tries_small_sizes_first():
    cex = stress_test(KADANE_SKIP, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=300)
    assert case_size(cex.case) <= 3


def test_stress_test_gives_the_same_answer_for_the_same_seed():
    a = stress_test(KADANE_SKIP, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=100, seed=7)
    b = stress_test(KADANE_SKIP, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=100, seed=7)
    assert a.input == b.input and a.tests_run == b.tests_run


def test_stress_test_counts_a_crash_as_a_failure():
    bug = MENTORS["mentors-05"]                  # next greater: IndexError on an empty stack
    p = load_problem(bug["problem"])
    cex = stress_test(bug["code"], "python", p.brute, p.gen, n_tests=50)
    assert cex is not None and cex.verdict == "RE" and "IndexError" in cex.got


def test_stress_test_stops_when_the_time_budget_is_used_up():
    start = time.perf_counter()
    cex = stress_test(MAX_SUB.correct, "python", MAX_SUB.brute, MAX_SUB.gen, n_tests=100000,
                      time_budget=1.0)
    assert cex is None and time.perf_counter() - start < 6


@CPP
def test_stress_test_works_for_cpp():
    bug = MENTORS["mentors-06"]                  # sliding window, window one too wide
    p = load_problem(bug["problem"])
    cex = stress_test(bug["code"], "cpp", p.brute, p.gen, n_tests=150)
    assert cex is not None and cex.verdict == "OK"


# ---------------- shrink ----------------
def test_shrink_finds_the_smallest_failing_case():
    def has_negative(case):
        return any(x < 0 for x in case)
    small, steps = shrink([5, -3, 7, -8, 2], has_negative)
    assert small == [-1] and steps > 0


def test_shrink_keeps_the_case_if_nothing_smaller_fails():
    def is_exactly_this(case):
        return case == [4, 2]
    assert shrink([4, 2], is_exactly_this) == ([4, 2], 0)


def test_shrink_stops_after_max_tries():
    calls = []

    def never(case):
        calls.append(case)
        return False
    shrink(list(range(1, 60)), never, max_tries=25)
    assert len(calls) <= 25


def test_find_counterexample_shrinks_the_kadane_bug_to_two_numbers():
    cex = find_counterexample(KADANE_SKIP, "python", MAX_SUB.brute, MAX_SUB.gen, time_budget=10)
    assert len(cex.case) == 2 and cex.case[0] > 0 and cex.case[1] > 0


# ---------------- big_values_test ----------------


# ---------------- accept_brute ----------------


# ---------------- given code that uses your functions ----------------


def test_wrap_leetcode_runs_a_solution_class():
    code = ("class Solution:\n    def maxSubArray(self, nums: List[int]) -> int:\n"
            "        best = cur = nums[0]\n        for x in nums[1:]:\n"
            "            cur = max(x, cur + x)\n            best = max(best, cur)\n        return best\n")
    r = run_code(wrap_leetcode(code), "python", json.dumps([-2, 1, -3, 4, -1, 2, 1, -5, 4]) + "\n")
    assert r.verdict == "OK" and r.stdout.strip() == "6"
