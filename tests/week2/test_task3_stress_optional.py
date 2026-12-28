"""Task 3: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task3_stress_optional.py -v"""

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


@CPP
def test_big_values_catch_a_cpp_overflow_that_small_inputs_miss():
    bug = MENTORS["mentors-02"]                  # prefix sums in int
    p = load_problem(bug["problem"])
    assert stress_test(bug["code"], "cpp", p.brute, p.gen, n_tests=40) is None
    cex = big_values_test(bug["code"], "cpp", p.brute, p.gen)
    assert cex is not None and cex.verdict == "RE" and "overflow" in cex.got
    assert cex.found_by == "big values"


def test_big_values_skip_problems_without_generate_big():
    gen = SimpleNamespace(generate=lambda rng, n: "()", format_input=lambda c: c + "\n")
    assert big_values_test("print('YES')", "python", "print('YES')", gen) is None


def test_big_values_find_nothing_in_correct_code():
    assert big_values_test(MAX_SUB.correct, "python", MAX_SUB.brute, MAX_SUB.gen) is None


def test_accept_brute_accepts_a_correct_brute_force():
    assert accept_brute(MAX_SUB.brute, MAX_SUB) == (True, "ok")


def test_accept_brute_rejects_a_wrong_brute_force_and_names_the_sample():
    wrong = "n = int(input())\nprint(sum(map(int, input().split())))\n"   # sum of everything
    ok, reason = accept_brute(wrong, MAX_SUB)
    assert not ok and reason.startswith("sample ") and "printed" in reason


def test_accept_brute_rejects_a_brute_force_that_crashes():
    ok, reason = accept_brute("print(1 // 0)\n", MAX_SUB)
    assert not ok and reason == "sample 1: the brute force ended with RE"


def test_accept_brute_rejects_when_there_are_no_samples():
    ok, reason = accept_brute(MAX_SUB.brute, dataclasses.replace(MAX_SUB, samples=[]))
    assert not ok and "no sample" in reason


def test_get_brute_uses_the_llm_only_when_there_is_no_brute_and_checks_it():
    unknown = dataclasses.replace(MAX_SUB, brute="")
    good = lambda problem: MAX_SUB.brute                       # noqa: E731  (a fake LLM)
    bad = lambda problem: "print(0)\n"                          # noqa: E731
    assert get_brute(MAX_SUB, writer=bad) == MAX_SUB.brute     # pool problem: no LLM needed
    assert get_brute(unknown, writer=good) == MAX_SUB.brute
    with pytest.raises(BruteForceError):
        get_brute(unknown, writer=bad)

