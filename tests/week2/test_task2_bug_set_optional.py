"""Task 2: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task2_bug_set_optional.py -v"""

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


BROKEN = ZERO_START.replace("for x in a:", "for x in a")   # line 4 has no colon


def test_syntax_and_logic_accepts_a_fair_repair_that_is_still_wrong():
    e = entry("syntax_and_logic", BROKEN, bug_type="wrong_init", failing_input="2\n-5 -1\n",
              syntax_lines=[4], repaired_code=ZERO_START)
    assert check_syntax_and_logic(e, MAX_SUB) == []


def test_syntax_and_logic_rejects_code_that_compiles():
    e = entry("syntax_and_logic", ZERO_START, bug_type="wrong_init", failing_input="2\n-5 -1\n",
              syntax_lines=[4], repaired_code=ZERO_START)
    problems = check_syntax_and_logic(e, MAX_SUB)
    assert len(problems) == 1 and "compiles" in problems[0]


def test_syntax_and_logic_rejects_a_repair_that_also_fixed_the_logic():
    e = entry("syntax_and_logic", BROKEN, bug_type="wrong_init", failing_input="2\n-5 -1\n",
              syntax_lines=[4], repaired_code=GOOD_MAX_SUB)
    problems = check_syntax_and_logic(e, MAX_SUB)
    assert len(problems) == 1 and "not a fair repair" in problems[0]


def test_syntax_and_logic_rejects_a_repair_with_no_logic_bug():
    # fixing line 4 makes it right on this input, so the input does not show a logic bug
    e = entry("syntax_and_logic", BROKEN, bug_type="wrong_init", failing_input="2\n5 1\n",
              syntax_lines=[4], repaired_code=ZERO_START)
    problems = check_syntax_and_logic(e, MAX_SUB)
    assert len(problems) == 1 and "right answer" in problems[0]


def test_slow_accepts_a_correct_but_quadratic_solution():
    assert check_slow(entry("slow", SLOW_MAX_SUB, big_n=20000), MAX_SUB) == []


def test_slow_rejects_code_that_is_fast_enough():
    problems = check_slow(entry("slow", SLOW_MAX_SUB, big_n=50), MAX_SUB)
    assert len(problems) == 1 and "big_n bigger" in problems[0]


def test_slow_rejects_slow_code_that_is_also_wrong():
    wrong_slow = SLOW_MAX_SUB.replace("s += a[j]", "s = a[j]")   # only looks at single numbers
    problems = check_slow(entry("slow", wrong_slow, big_n=20000), MAX_SUB)
    assert len(problems) == 1 and "wrong answer on a small input" in problems[0]


@CPP
def test_every_mentor_syntax_and_slow_entry_passes_the_checker():
    for e in load_entries(BUG_SET_DIR / "mentors.jsonl"):
        if e["kind"] in ("syntax_and_logic", "slow"):
            assert check_entry(e) == [], e["id"]
