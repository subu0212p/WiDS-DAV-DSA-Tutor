"""Task 5: the agent. Every test uses a FAKE model that replies from a script, and most use fake
tools, so they are fast and need no Ollama.
Run them with:   pytest tests/week2/test_task5_agent.py -v"""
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


# ---------------- parse_action ----------------
def test_parse_action_reads_a_clean_reply():
    action, error = parse_action('{"thought": "t", "tool": "stress_test", "args": {}}', NAMES)
    assert error is None and action.tool == "stress_test" and action.args == {}


def test_parse_action_finds_json_inside_fences_and_chatter():
    reply = 'Sure! Here is my step:\n```json\n{"thought": "x", "tool": "speed_check"}\n```'
    action, error = parse_action(reply, NAMES)
    assert error is None and action.tool == "speed_check" and action.args == {}


def test_parse_action_explains_broken_json():
    action, error = parse_action('{"tool": "stress_test", "args": {', NAMES)
    assert action is None and ("JSON" in error or "json" in error)


def test_parse_action_rejects_a_made_up_tool_and_lists_the_real_ones():
    action, error = parse_action('{"tool": "fix_the_code", "args": {}}', NAMES)
    assert action is None and "fix_the_code" in error and "stress_test" in error and "finish" in error


def test_parse_action_rejects_args_that_are_not_an_object():
    action, error = parse_action('{"tool": "search_notes", "args": "prefix sums"}', NAMES)
    assert action is None and "args" in error


# ---------------- run_agent ----------------
def test_run_agent_runs_the_chosen_tools_then_finishes():
    tools, calls = fake_tools(stress_test=CEX)
    chat = script(act("run_samples"), act("stress_test"),
                  act("finish", found_bug=True, question="What should the answer be for -1?"))
    r = run_agent(ctx(), chat, tools)
    assert calls == ["run_samples", "stress_test"] and r.found_bug and not r.used_fallback
    assert r.question == "What should the answer be for -1?" and r.steps == 3
    assert "Result: " in chat.seen[1][-1]           # the tool result was sent back to the model


def test_run_agent_enforces_the_evidence_rule():
    tools, calls = fake_tools(stress_test=CEX)
    chat = script(act("finish", found_bug=True, question="?"), act("stress_test"),
                  act("finish", found_bug=True, question="Why?"))
    r = run_agent(ctx(), chat, tools)
    assert chat.seen[1][-1] == NO_EVIDENCE          # the bug claim without evidence was refused
    assert calls == ["stress_test"] and r.found_bug


def test_run_agent_retries_once_on_an_unreadable_reply():
    tools, calls = fake_tools()
    chat = script("I think the bug is on line 3.", act("finish", found_bug=False))
    r = run_agent(ctx(), chat, tools)
    assert r.retries == 1 and not r.used_fallback and "could not be read" in chat.seen[1][-1]


def test_run_agent_uses_the_fallback_after_two_bad_replies():
    tools, calls = fake_tools(stress_test=CEX)
    r = run_agent(ctx(), script("no json here", "still none"), tools)
    assert r.used_fallback and calls == ["run_samples", "stress_test"] and r.found_bug


def test_run_agent_stops_after_max_steps():
    tools, calls = fake_tools()
    chat = script(*[act("run_samples")] * 20)
    r = run_agent(ctx(), chat, tools, max_steps=4)
    assert r.steps == 4 and r.used_fallback


def test_run_agent_without_a_model_uses_the_fallback_plan():
    tools, calls = fake_tools()
    r = run_agent(ctx("I get Time Limit Exceeded"), None, tools)
    assert r.used_fallback and calls[0] == "speed_check" and not r.found_bug


def test_run_agent_does_nothing_when_the_code_cannot_run():
    tools, calls = fake_tools()
    r = run_agent(ctx(logic_testable=False), script(act("run_samples")), tools)
    assert calls == [] and r.evidence == []


# ---------------- evidence_query ----------------


# ---------------- question_is_safe ----------------


# ---------------- compose_reply ----------------
def test_compose_reply_puts_logic_first_then_syntax_then_notes():
    c = ctx(syntax_issues=[SyntaxIssue(6, "expected ':'")])
    reply = compose_reply(c, [PASS, CEX], "What should the answer be for -1?", [("Kadane", "Idea")])
    assert reply.index("What I found") < reply.index("Syntax fixes") < reply.index("To read")
    assert "the expected output is '-1'" in reply and "line 6: expected ':'" in reply


def test_compose_reply_replaces_an_unsafe_question():
    reply = compose_reply(ctx(), [CEX], "Change best = 0 to best = a[0]?", [])
    assert "best = a[0]" not in reply and "?" in reply


def test_compose_reply_when_nothing_was_found():
    reply = compose_reply(ctx(), [PASS], None, [])
    assert reply.startswith("I could not find a problem") and "evidence, not proof" in reply


def test_compose_reply_when_the_code_cannot_run():
    c = ctx(syntax_issues=[SyntaxIssue(3, "expected ':'")], logic_testable=False)
    reply = compose_reply(c, [], None, [])
    assert "could not run your code" in reply and "line 3" in reply


# ---------------- the whole tutor, with the real tools ----------------
def test_solve_doubt_finds_the_kadane_bug_with_a_fake_model():
    bug = ("n = int(input())\na = list(map(int, input().split()))\nbest = cur = 0\nfor x in a:\n"
           "    cur = max(x, cur + x)\n    best = max(best, cur)\nprint(best)\n")
    chat = script(act("run_samples"), act("finish", found_bug=True,
                                          question="What should the answer be when all numbers are negative?"))
    answer = solve_doubt("Passes the first sample but fails others. Why?", bug, "python", MAX_SUB,
                         chat=chat, search=lambda q, k=2: [])
    assert answer.agent.found_bug and "What I found" in answer.reply and "'-1'" in answer.reply
