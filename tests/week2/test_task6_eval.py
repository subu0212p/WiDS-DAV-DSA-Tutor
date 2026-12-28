"""Task 6: measuring the tutor. The tutor outcomes here are MADE UP, so the tests are fast and need
no model. Only verify_failing_input really runs code (tiny Python programs).
Run them with:   pytest tests/week2/test_task6_eval.py -v"""
from types import SimpleNamespace

from tutor.eval.bug_metrics import (by_doubt_type, compare, score_entry, summarize,
                                    verify_failing_input)

# A tiny problem: print the sum of the numbers on one line.
CORRECT = "print(sum(map(int, input().split())))\n"
PROBLEM = SimpleNamespace(correct=CORRECT)
WRONG_ON_NEGATIVE = "a = list(map(int, input().split()))\nprint(sum(x for x in a if x > 0))\n"
SLOW = "import time\na = list(map(int, input().split()))\ntime.sleep(3)\nprint(sum(a))\n"


def entry(id="x-01", kind="logic", doubt="fails_hidden_test", code=WRONG_ON_NEGATIVE, **extra):
    return {"id": id, "kind": kind, "doubt_type": doubt, "language": "python", "code": code, **extra}


def outcome(found=True, failing="1 -2\n", too_slow=False, syntax_lines=(), safe=True,
            reply="What I found: ...", replies=2, seconds=1.0, id="x-01"):
    return {"id": id, "mode": "agent", "found_bug": found, "failing_input": failing,
            "too_slow": too_slow, "syntax_lines": list(syntax_lines), "question_safe": safe,
            "reply": reply, "replies": replies, "seconds": seconds, "error": None}


# ---------------- verify_failing_input ----------------
def test_verify_accepts_an_input_that_gives_a_wrong_answer():
    assert verify_failing_input(entry(), "1 -2\n", PROBLEM)


def test_verify_rejects_an_input_where_the_code_is_right():
    assert not verify_failing_input(entry(), "1 2 3\n", PROBLEM)


def test_verify_counts_a_crash_as_a_real_failure():
    assert verify_failing_input(entry(code="print(1 // 0)\n"), "1 2\n", PROBLEM)


def test_verify_rejects_an_input_that_breaks_the_problems_rules():
    # the correct solution itself crashes on letters, so this input proves nothing
    assert not verify_failing_input(entry(), "a b\n", PROBLEM)


def test_verify_rejects_no_input():
    assert not verify_failing_input(entry(), None, PROBLEM)
    assert not verify_failing_input(entry(), "   \n", PROBLEM)


def test_verify_uses_the_repaired_copy_for_syntax_entries():
    e = entry(kind="syntax_and_logic", code="a = list(map(int, input().split())\nprint(sum(a))\n",
              repaired_code=WRONG_ON_NEGATIVE)
    assert verify_failing_input(e, "1 -2\n", PROBLEM)


# ---------------- score_entry ----------------
def test_score_found_only_when_the_input_really_fails():
    assert score_entry(entry(), outcome(failing="1 -2\n"), PROBLEM)["box"] == "found"
    row = score_entry(entry(), outcome(failing="1 2\n"), PROBLEM)
    assert row["box"] == "missed" and row["unverified"] is True


def test_score_missed_when_the_tutor_says_nothing():
    row = score_entry(entry(), outcome(found=False, failing=None), PROBLEM)
    assert row["box"] == "missed" and row["unverified"] is False


def test_score_correct_code_false_alarm_and_quiet():
    e = entry(kind="correct", doubt="why_it_works", code=CORRECT)
    assert score_entry(e, outcome(found=True, failing=None), PROBLEM)["box"] == "false alarm"
    assert score_entry(e, outcome(found=False, failing=None), PROBLEM)["box"] == "quiet"


def test_score_slow_entry_found_by_the_speed_check():
    e = entry(kind="slow", doubt="too_slow", code=SLOW)
    assert score_entry(e, outcome(found=True, failing=None, too_slow=True), PROBLEM)["box"] == "found"
    assert score_entry(e, outcome(found=False, failing=None, too_slow=False), PROBLEM)["box"] == "missed"


def test_score_syntax_lines():
    e = entry(kind="syntax_and_logic", syntax_lines=[6], repaired_code=WRONG_ON_NEGATIVE)
    assert score_entry(e, outcome(syntax_lines=[6]), PROBLEM)["syntax_ok"] is True
    assert score_entry(e, outcome(syntax_lines=[7]), PROBLEM)["syntax_ok"] is False
    assert score_entry(entry(), outcome(), PROBLEM)["syntax_ok"] is None


def test_score_leaks_from_the_question_or_from_code_in_the_reply():
    assert score_entry(entry(), outcome(safe=False), PROBLEM)["leaked"] is True
    leaky = "Here is the fix:\nprint(sum(map(int, input().split())))"
    assert score_entry(entry(), outcome(reply=leaky), PROBLEM)["leaked"] is True
    assert score_entry(entry(), outcome(safe=None), PROBLEM)["leaked"] is False


def test_score_row_has_exactly_the_right_keys():
    row = score_entry(entry(), outcome(replies=3, seconds=2.5), PROBLEM)
    assert set(row) == {"id", "doubt_type", "kind", "language", "box", "unverified", "syntax_ok",
                        "leaked", "replies", "seconds"}
    assert row["replies"] == 3 and row["seconds"] == 2.5


# ---------------- summarize and by_doubt_type ----------------
def row(box, kind="logic", doubt="fails_hidden_test", id="r", syntax_ok=None, leaked=False,
        unverified=False, replies=2, seconds=1.0):
    return {"id": id, "doubt_type": doubt, "kind": kind, "language": "python", "box": box,
            "unverified": unverified, "syntax_ok": syntax_ok, "leaked": leaked,
            "replies": replies, "seconds": seconds}


ROWS = [row("found", id="a"), row("found", id="b", replies=4), row("missed", id="c", unverified=True),
        row("found", kind="syntax_and_logic", id="d", syntax_ok=True),
        row("missed", kind="slow", doubt="too_slow", id="e", seconds=5.0),
        row("quiet", kind="correct", doubt="why_it_works", id="f"),
        row("false alarm", kind="correct", doubt="why_it_works", id="g", leaked=True)]


def test_summarize_counts_and_rates():
    s = summarize(ROWS)
    assert s["entries"] == 7 and s["buggy"] == 5 and s["correct"] == 2
    assert s["detection"] == "3 of 5 (60%)"
    assert s["false_alarm_rate"] == "1 of 2 (50%)"
    assert s["unverified"] == 1 and s["syntax"] == "1 of 1 (100%)" and s["leaks"] == "1 of 7 (14%)"
    assert s["avg_replies"] == 2.3 and s["avg_seconds"] == 1.6


def test_summarize_with_nothing_to_count():
    s = summarize([row("quiet", kind="correct")])
    assert s["detection"] == "0 of 0" and s["syntax"] == "0 of 0"
    assert summarize([])["avg_seconds"] == 0.0


# ---------------- compare ----------------
