"""Task 5: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task5_agent_optional.py -v"""

import json


import pytest


from tutor.agent import (NO_EVIDENCE, compose_reply, evidence_query, parse_action,
                         question_is_safe, run_agent, solve_doubt)


from tutor.problems import load_problem


from tutor.tools.registry import Context, Tool, ToolResult


from tutor.tools.sandbox import SyntaxIssue


NAMES = ["run_samples", "stress_test", "speed_check", "search_notes"]


MAX_SUB = load_problem("max-subarray-sum")


def script(*replies):
    """A fake model: returns the replies in order, and remembers what it was sent."""
    replies = list(replies)
    def chat(messages):
        chat.seen.append([m["content"] for m in messages])
        return replies.pop(0) if replies else '{"tool": "finish", "args": {"found_bug": false}}'
    chat.seen = []
    return chat


def act(tool, **args):
    return json.dumps({"thought": "test", "tool": tool, "args": args})


CEX = ToolResult("Stress test FOUND a failing input ... Your code printed '0'", True,
                 "On the input\n1\n-1\nthe expected output is '-1', but your code printed '0'.",
                 {"input": "1\n-1\n", "case": [-1], "verdict": "OK"})


PASS = ToolResult("Sample 1: PASS", False, "Your code passes all the sample tests.")


def fake_tools(**results):
    """Fake tools that return fixed results and count their calls."""
    calls = []
    def make(name, res):
        def f(ctx, **args):
            calls.append(name)
            return res
        return Tool(name, f"fake {name}", f)
    tools = {n: make(n, results.get(n, ToolResult(f"{n}: nothing found", False, f"{n} found nothing.")))
             for n in NAMES}
    return tools, calls


def ctx(question="It fails a hidden test", **kw):
    return Context(question=question, code="print(0)\n", problem=MAX_SUB, original_code="print(0)\n", **kw)


def test_evidence_query_uses_the_evidence_not_the_question():
    q = evidence_query(ctx("my code fails on test 7"), [PASS, CEX])
    assert "Maximum subarray sum" in q and "negative numbers" in q and "test 7" not in q


def test_evidence_query_for_overflow_and_exponential_recursion():
    overflow = ToolResult("ended with RE: main.cpp:11: runtime error: signed integer overflow", True)
    assert "integer overflow long long" in evidence_query(ctx(), [overflow])
    slow = ToolResult("too slow", True, "", {"growth": "too fast to measure", "stopped_at": 128,
                                            "slope": None, "needed": "O(n^2)"})
    assert "memoization" in evidence_query(ctx(), [slow])


def test_question_is_safe_accepts_a_real_guiding_question():
    assert question_is_safe("What should the answer be when every number is negative?")


@pytest.mark.parametrize("q", [
    "Change best = 0 to best = a[0]?",
    "Why not write `for i in range(n)`?",
    "Your best should be a[0] instead of 0.",
    "What happens at `for x in a[1:]`?",
    "What does cur = max(x, cur + x) do on the first number?",
    "",
    None,
])
def test_question_is_safe_rejects_answers_code_and_non_questions(q):
    assert not question_is_safe(q)

