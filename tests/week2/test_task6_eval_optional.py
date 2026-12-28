"""Task 6: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task6_eval_optional.py -v"""

from types import SimpleNamespace


from tutor.eval.bug_metrics import (by_doubt_type, compare, score_entry, summarize,
                                    verify_failing_input)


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


def test_by_doubt_type_groups_in_order():
    t = by_doubt_type(ROWS)
    assert list(t) == ["fails_hidden_test", "too_slow", "why_it_works"]
    assert t["fails_hidden_test"]["detection"] == "3 of 4 (75%)"
    assert t["why_it_works"]["false_alarm_rate"] == "1 of 2 (50%)"


def test_compare_uses_only_the_entries_every_tutor_ran():
    tools = [row("found", id="a"), row("missed", id="b"), row("found", id="c")]
    agent = [row("found", id="c"), row("found", id="a")]                 # did not run b
    common, s = compare({"tools": tools, "agent": agent})
    assert common == ["a", "c"]
    assert s["tools"]["detection"] == "2 of 2 (100%)" and s["agent"]["entries"] == 2
    assert compare({}) == ([], {})

