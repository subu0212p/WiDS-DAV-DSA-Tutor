"""Task 2: the bug-set checker. These tests run small programs, so they take some seconds.
Run them with:   pytest tests/week2/test_task2_bug_set.py -v
They use your Task 1 sandbox, so finish Task 1 first."""
import pytest

from benchmark.validate_code_sets import (check_correct, check_entry, check_logic, check_mix,
                                          check_slow, check_syntax_and_logic, load_entries,
                                          BUG_SET_DIR)
from tutor.problems import load_problem
from tutor.tools.sandbox import cpp_available

CPP = pytest.mark.skipif(not cpp_available(), reason="g++ is not installed (see the setup guide)")

MAX_SUB = load_problem("max-subarray-sum")
GOOD_MAX_SUB = ("n = int(input())\na = list(map(int, input().split()))\nbest = cur = a[0]\n"
                "for x in a[1:]:\n    cur = max(x, cur + x)\n    best = max(best, cur)\nprint(best)\n")
ZERO_START = GOOD_MAX_SUB.replace("best = cur = a[0]\nfor x in a[1:]:", "best = cur = 0\nfor x in a:")
SLOW_MAX_SUB = ("n = int(input())\na = list(map(int, input().split()))\nbest = a[0]\n"
                "for i in range(n):\n    s = 0\n    for j in range(i, n):\n        s += a[j]\n"
                "        best = max(best, s)\nprint(best)\n")


def entry(kind, code, **extra):
    e = {"id": "test-01", "author": "test", "problem": "max-subarray-sum", "language": "python",
         "kind": kind, "doubt_type": "fails_hidden_test", "description": "a test entry",
         "question": "why?", "code": code}
    e.update(extra)
    return e


# ---------------- logic ----------------
def test_logic_accepts_a_real_bug_with_an_input_that_shows_it():
    e = entry("logic", ZERO_START, bug_type="wrong_init", failing_input="2\n-5 -1\n")
    assert check_logic(e, MAX_SUB) == []


def test_logic_rejects_an_input_on_which_the_code_is_right():
    e = entry("logic", ZERO_START, bug_type="wrong_init", failing_input="2\n5 1\n")
    problems = check_logic(e, MAX_SUB)
    assert len(problems) == 1 and "right answer" in problems[0]


def test_logic_rejects_an_input_that_breaks_the_rules():
    e = entry("logic", ZERO_START, bug_type="wrong_init", failing_input="hello\n")
    problems = check_logic(e, MAX_SUB)
    assert len(problems) == 1 and "input rules" in problems[0]


def test_logic_counts_a_crash_as_showing_the_bug():
    crash = GOOD_MAX_SUB.replace("best = cur = a[0]", "best = cur = a[n]")
    e = entry("logic", crash, bug_type="off_by_one", failing_input="1\n4\n")
    assert check_logic(e, MAX_SUB) == []


def test_logic_rejects_code_that_does_not_compile():
    e = entry("logic", ZERO_START.replace("for x in a:", "for x in a"), bug_type="wrong_init",
              failing_input="2\n-5 -1\n")
    problems = check_logic(e, MAX_SUB)
    assert len(problems) == 1 and "compile" in problems[0]


@CPP
def test_logic_works_for_cpp_and_an_overflow_counts_as_the_bug():
    code = ("#include <iostream>\nint main() {\n    int n;\n    std::cin >> n;\n    int s = 0, best = -2000000000;\n"
            "    for (int i = 0; i < n; i++) { int x; std::cin >> x; s = (s + x > x) ? s + x : x;"
            " if (s > best) best = s; }\n    std::cout << best << std::endl;\n}\n")
    e = entry("logic", code, language="cpp", bug_type="overflow",
              failing_input="3\n1000000000 1000000000 1000000000\n")
    assert check_logic(e, MAX_SUB) == []


# ---------------- syntax_and_logic ----------------
BROKEN = ZERO_START.replace("for x in a:", "for x in a")   # line 4 has no colon


# ---------------- slow ----------------


# ---------------- correct ----------------
def test_correct_accepts_a_different_but_correct_solution():
    assert check_correct(entry("correct", SLOW_MAX_SUB), MAX_SUB) == []


def test_correct_rejects_buggy_code_and_shows_the_input():
    problems = check_correct(entry("correct", ZERO_START), MAX_SUB)
    assert len(problems) == 1 and "wrong on this input" in problems[0]


# ---------------- putting it together (given code, checked here too) ----------------
def test_check_entry_reports_missing_fields_before_running_anything():
    problems = check_entry({"id": "x", "kind": "logic"})
    assert any("missing field" in p for p in problems)


def test_check_mix_wants_three_logic_and_one_correct():
    four = [entry("logic", "", bug_type=t, id=f"t-{i}") for i, t in
            enumerate(["off_by_one", "wrong_init", "overflow"])]
    four += [entry("correct", "", id="t-6", language="cpp")]
    assert check_mix(four) == []
    four[1]["bug_type"] = "off_by_one"
    assert check_mix(four) == ["the 3 logic entries must have 3 different bug types"]


def test_check_mix_accepts_the_optional_entries_once_each():
    six = [entry("logic", "", bug_type=t, id=f"t-{i}") for i, t in
           enumerate(["off_by_one", "wrong_init", "overflow"])]
    six += [entry("syntax_and_logic", "", id="t-4"), entry("slow", "", id="t-5"),
            entry("correct", "", id="t-6", language="cpp")]
    assert check_mix(six) == []
    six[3] = entry("slow", "", id="t-4")
    assert check_mix(six) == ["at most 1 slow entry (it is optional), found 2"]


@CPP
def test_every_mentor_logic_and_correct_entry_passes_the_checker():
    for e in load_entries(BUG_SET_DIR / "mentors.jsonl"):
        if e["kind"] in ("logic", "correct"):
            assert check_entry(e) == [], e["id"]
