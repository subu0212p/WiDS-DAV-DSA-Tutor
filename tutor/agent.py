"""Task 5: the agent. It reads a doubt, decides which tools to run, and writes the reply.

The loop (this is "ReAct": reason, then act):
    the model thinks and picks ONE tool  ->  we run it  ->  the model reads the result  ->  repeat
    ... until the model says "finish".

The model replies with ONE JSON object every time, for example
    {"thought": "The student says it fails a hidden test, so I'll stress test it.",
     "tool": "stress_test", "args": {}}
and to stop:
    {"thought": "The stress test found a failing input.", "tool": "finish",
     "args": {"found_bug": true, "question": "What should the answer be when every number is negative?"}}

The facts in the reply always come from the TOOLS, never from the model. The model only chooses
tools and writes one guiding question. That keeps a small local model (Ollama) honest.

You write five functions in this file:
    parse_action(reply)          read the model's JSON, or say clearly what is wrong with it
    run_agent(ctx, chat, ...)    the loop, with a step limit, one retry, a fallback and the evidence rule
    evidence_query(ctx, evidence)   a notes-search query built from the evidence
    question_is_safe(question)   reject a guiding question that gives the answer away
    compose_reply(ctx, evidence, question, notes)   the reply: logic first, then syntax
Given: the prompt, prepare_code (the syntax gate), the fallback plan, template_question and
solve_doubt, which puts everything together.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable

from tutor.tools.registry import TOOLS, Context, Tool, ToolResult, call_tool, describe_tools, numbered

MAX_STEPS = 6

# ----------------------------------------------------------------------------
# Given: the prompt. Read it word for word: you will change it in Week 3.
# ----------------------------------------------------------------------------
SYSTEM_PROMPT = """You are a patient tutor for data structures and algorithms. A student sends a
doubt and their code. You find EVIDENCE with tools; you never guess.

Tools:
{tools}
- finish: Stop. Arguments: {{"found_bug": true or false, "question": "one guiding question for the student"}}

Reply with ONE JSON object and nothing else:
{{"thought": "<one sentence: what you do next and why>", "tool": "<tool name>", "args": {{...}}}}

Rules:
- One tool per reply. After each tool you get its result, then you reply again.
- "found_bug": true ONLY if a tool result showed the code failing or too slow.
- The question must help the student find the problem themselves. No code, and do not say the fix.
- For "wrong answer", "fails a hidden test" or "crash": run_samples, then stress_test.
- For "too slow" or "Time Limit Exceeded": speed_check.
- Finish as soon as you have evidence, or when the tools found nothing wrong.

Example
Student: "My solution passes the samples but fails test 7."
You: {{"thought": "The samples pass, so I need a hidden-test style input: stress test.", "tool": "stress_test", "args": {{}}}}
Result: Stress test FOUND a failing input ... Input: 1 / -1  Expected output: -1  Your code printed: 0
You: {{"thought": "There is evidence: the input -1 gives 0 instead of -1.", "tool": "finish", "args": {{"found_bug": true, "question": "Trace your code by hand on the array -1. What is the value of best after the loop, and what should it be?"}}}}"""

USER_TEMPLATE = """Student's doubt: {question}

Problem:
{problem}

Student's code ({language}), with line numbers:
{code}
{syntax_note}"""

NO_EVIDENCE = ("You said found_bug is true, but no tool result has shown the code failing or too "
               "slow yet. Run a tool that can show it (stress_test, run_samples or speed_check), "
               "or finish with found_bug false.")


def build_messages(ctx: Context, tools: dict[str, Tool]) -> list[dict]:
    """The first two messages of the conversation. Given."""
    problem = ctx.problem.describe() if ctx.problem is not None else "(not in our problem pool)"
    note = ""
    if ctx.syntax_issues and ctx.logic_testable:
        note = ("\nNote: the code had syntax errors. The tools run a copy where ONLY those lines "
                "were repaired, so you can still look for the logic problem.")
    elif ctx.syntax_issues:
        note = "\nNote: the code has syntax errors that could not be repaired, so it cannot be run."
    return [{"role": "system", "content": SYSTEM_PROMPT.format(tools=describe_tools(tools))},
            {"role": "user", "content": USER_TEMPLATE.format(
                question=ctx.question, problem=problem, language=ctx.language,
                code=numbered(ctx.original_code or ctx.code), syntax_note=note)}]


@dataclass
class Action:
    thought: str
    tool: str
    args: dict


@dataclass
class AgentResult:
    evidence: list[ToolResult] = field(default_factory=list)   # every tool result, in order
    tools_used: list[str] = field(default_factory=list)
    found_bug: bool = False
    question: str | None = None       # the model's guiding question (None if it gave none)
    steps: int = 0                    # how many replies the model gave
    retries: int = 0                  # how many unreadable replies were retried
    used_fallback: bool = False       # True if the plain fallback plan had to take over
    transcript: list[dict] = field(default_factory=list)


# ----------------------------------------------------------------------------
# You write: parse_action
# ----------------------------------------------------------------------------
def parse_action(reply: str, tool_names: list[str]) -> tuple[Action | None, str | None]:
    """Read one model reply. Returns (Action, None) if it is fine, or (None, error) if not.

    Small models often wrap the JSON in ```json fences or add a sentence before it. So:
      1. Take the text from the first "{" to the last "}". None found ->
         (None, "I could not find a JSON object in your reply.")
      2. json.loads it. If that fails -> (None, f"Your JSON is not valid: {error}")
      3. It must be a dict with a "tool" key whose value is in tool_names or is "finish",
         otherwise -> (None, f"Unknown tool {tool!r}. Use one of: {', '.join(tool_names)}, finish")
      4. "args" is optional (default {}); if present it must be a dict, otherwise
         -> (None, "args must be a JSON object, like {}")
      5. Return (Action(thought, tool, args), None); thought defaults to "".
    The error messages matter: the agent sends them back to the model so it can fix its reply.
    """
    # TODO (Task 5)
    start, end = reply.find("{"), reply.rfind("}")
    if start == -1 or end < start:
        return None, "I could not find a JSON object in your reply."
    try:
        data = json.loads(reply[start:end + 1])
    except json.JSONDecodeError as error:
        return None, f"Your JSON is not valid: {error}"
    tool = data.get("tool") if isinstance(data, dict) else None
    if not isinstance(tool, str) or (tool != "finish" and tool not in tool_names):
        return None, f"Unknown tool {tool!r}. Use one of: {', '.join(tool_names)}, finish"
    args = data.get("args", {})
    if not isinstance(args, dict):
        return None, "args must be a JSON object, like {}"
    return Action(data.get("thought", ""), tool, args), None


# ----------------------------------------------------------------------------
# Given: the fallback plan, used when the model can't be used or can't be understood
# ----------------------------------------------------------------------------
SLOW_WORDS = ("tle", "time limit", "too slow", "slow", "takes forever", "hangs", "timeout")


def fallback_plan(ctx: Context) -> list[str]:
    """A fixed, sensible order of tools, chosen from the doubt's words. No model needed."""
    if any(w in ctx.question.lower() for w in SLOW_WORDS):
        return ["speed_check", "run_samples", "stress_test"]
    return ["run_samples", "stress_test", "speed_check"]


# ----------------------------------------------------------------------------
# You write: run_agent
# ----------------------------------------------------------------------------
def run_agent(ctx: Context, chat: Callable[[list[dict]], str] | None,
              tools: dict[str, Tool] = TOOLS, max_steps: int = MAX_STEPS) -> AgentResult:
    """The agent loop. `chat(messages)` sends the conversation to the model and returns its reply
    (None means "no model": go straight to the fallback plan).

    result = AgentResult(); messages = build_messages(ctx, tools); retries_left = 1
    If ctx.logic_testable is False: the code can't run, so return result right away.
    Repeat up to max_steps times (stop early if chat is None):
      1. reply = chat(messages); result.steps += 1
         Add {"role": "assistant", "content": reply} to messages.
      2. action, error = parse_action(reply, list(tools))
         If error: if retries_left > 0, add a user message
             f"Your reply could not be read: {error} Reply with one JSON object only."
           decrease retries_left, add 1 to result.retries, and go to the next round.
           If no retries are left: stop the loop (the fallback below takes over).
      3. If action.tool == "finish":
           found = bool(action.args.get("found_bug"))
           THE EVIDENCE RULE: if found is True but no result in result.evidence has
           failed == True, add a user message NO_EVIDENCE and go to the next round.
           Otherwise set result.found_bug = found, result.question = action.args.get("question"),
           result.transcript = messages, and return result.
      4. Otherwise: r = call_tool(tools, action.tool, action.args, ctx)
         append r to result.evidence and action.tool to result.tools_used,
         and add a user message "Result: " + r.text
    After the loop (no proper finish): set result.used_fallback = True, run every tool from
    fallback_plan(ctx) that is in `tools` and not yet in result.tools_used (with args {}), adding
    them to evidence and tools_used the same way, but STOP as soon as one has failed == True.
    Then result.found_bug = any(r.failed for r in result.evidence), result.transcript = messages,
    and return result.
    """
    # TODO (Task 5)
    result = AgentResult()
    messages = build_messages(ctx, tools)
    retries_left = 1
    if not ctx.logic_testable:
        return result

    for _ in range(max_steps if chat is not None else 0):
        reply = chat(messages)
        result.steps += 1
        messages.append({"role": "assistant", "content": reply})
        action, error = parse_action(reply, list(tools))

        if error:
            if retries_left == 0:
                break
            retries_left -= 1
            result.retries += 1
            messages.append({"role": "user", "content":
                             f"Your reply could not be read: {error} Reply with one JSON object only."})
            continue

        if action.tool == "finish":
            found = bool(action.args.get("found_bug"))
            if found and not any(r.failed for r in result.evidence):
                messages.append({"role": "user", "content": NO_EVIDENCE})
                continue
            result.found_bug = found
            result.question = action.args.get("question")
            result.transcript = messages
            return result

        r = call_tool(tools, action.tool, action.args, ctx)
        result.evidence.append(r)
        result.tools_used.append(action.tool)
        messages.append({"role": "user", "content": "Result: " + r.text})

    result.used_fallback = True
    for name in fallback_plan(ctx):
        if name not in tools or name in result.tools_used:
            continue
        r = call_tool(tools, name, {}, ctx)
        result.evidence.append(r)
        result.tools_used.append(name)
        if r.failed:
            break
    result.found_bug = any(r.failed for r in result.evidence)
    result.transcript = messages
    return result


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: evidence_query
# ----------------------------------------------------------------------------
def evidence_query(ctx: Context, evidence: list[ToolResult]) -> str:
    """A notes-search query built from what the tools FOUND, not from the student's words.
    ("my code fails on a hidden test" finds nothing useful; "maximum subarray sum negative
    numbers" finds the right article.)

    Start with the problem's title (ctx.problem.title) if the problem is known.
    Then look at the first failed result in evidence (r.failed is True), and add words:
      - "overflow" in its text (C++ sanitizer)        -> "integer overflow long long"
      - "IndexError" or "out of range" in its text    -> "index out of range empty edge case"
      - it has r.data["case"] and every number inside the case is negative
        (use the given helper numbers_in(case))       -> "negative numbers"
      - r.data has a "growth" key (so it came from speed_check):
          if r.data["stopped_at"] is not None and r.data["slope"] is None (it hung almost at
          once, the sign of exponential recursion) -> "recursion memoization dynamic programming"
          otherwise                                -> f"faster algorithm {r.data['needed']}"
    If nothing failed, add the student's question instead.
    Return all the parts joined with spaces.
    """
    # OPTIONAL (Task 5, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return (ctx.problem.title + " " if ctx.problem else "") + ctx.question


def numbers_in(case) -> list[int]:
    """Every whole number inside a test case (lists, tuples, nested). Given."""
    if isinstance(case, bool):
        return []
    if isinstance(case, int):
        return [case]
    if isinstance(case, (list, tuple)):
        return [x for part in case for x in numbers_in(part)]
    return []


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: question_is_safe
# ----------------------------------------------------------------------------
CODE_SIGNS = ("`", " = ", "==", "+=", "-=", "range(", "[i]", ";", "return ", "def ", "for (", "int ")
FIX_WORDS = ("change ", "replace ", "should be ", "instead of ", "fix it by", "the fix is",
             "the answer is", "use long long", "initialize ")


def question_is_safe(question: str | None) -> bool:
    """Is the model's guiding question safe to show? False if ANY of these is true:
      - it is None or empty (after .strip())
      - it does not end with "?"
      - it is longer than 300 characters (a question, not a lecture)
      - it contains any of CODE_SIGNS (code gives the answer away)
      - its lowercase version contains any of FIX_WORDS (telling the fix gives it away)
    Otherwise True.
    """
    # OPTIONAL (Task 5, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return False


def template_question(evidence: list[ToolResult]) -> str:
    """A safe guiding question built without a model, from the first failed result. Given."""
    failed = next((r for r in evidence if r.failed), None)
    if failed is None:
        return "Which input would be the hardest for your code? Can you try it by hand?"
    if "growth" in failed.data:
        return ("How many times does your code repeat its inner work when n doubles, and what "
                "does that mean for the biggest n allowed?")
    if failed.data.get("verdict") not in (None, "OK"):
        return ("Look at the error and the line it points to. What values do the variables on "
                "that line have for this input?")
    return ("Trace your code by hand on this input. At which step does it first differ from "
            "what you expected?")


# ----------------------------------------------------------------------------
# You write: compose_reply
# ----------------------------------------------------------------------------
def compose_reply(ctx: Context, evidence: list[ToolResult], question: str | None,
                  notes: list[tuple[str, str]]) -> str:
    """The reply to the student, as plain text. The ORDER is the point:

    1. The logic part (first, because that is where the learning is):
       - if ctx.logic_testable is False: "I could not run your code until the syntax errors
         below are fixed, so I could not check the logic yet."
       - else if some result has failed == True (take the first one):
           "What I found:\\n" + its summary
           then "\\n\\nA question to think about:\\n" + the question if question_is_safe(question),
           otherwise template_question(evidence)
       - else: "I could not find a problem: " + the summaries of the results that have
         failed == False, joined with " " (or "the checks I ran found nothing wrong." if none),
         then " That is evidence, not proof."
    2. The syntax part (if ctx.syntax_issues), said directly, AFTER the logic:
       "\\n\\nSyntax fixes (separate from the logic above):" then one line per issue:
       "\\n- line {issue.line}: {issue.message}"
    3. The notes (if notes is not empty): "\\n\\nTo read: " + "; ".join(f"{t} > {s}" for t, s in notes)
    Never include corrected code.
    """
    # TODO (Task 5)
    failed = next((r for r in evidence if r.failed), None)
    if not ctx.logic_testable:
        reply = ("I could not run your code until the syntax errors below are fixed, "
                 "so I could not check the logic yet.")
    elif failed is not None:
        ask = question if question_is_safe(question) else template_question(evidence)
        reply = f"What I found:\n{failed.summary}\n\nA question to think about:\n{ask}"
    else:
        passed = [r.summary for r in evidence if r.failed is False]
        reply = ("I could not find a problem: "
                 + (" ".join(passed) or "the checks I ran found nothing wrong.")
                 + " That is evidence, not proof.")
    if ctx.syntax_issues:
        reply += "\n\nSyntax fixes (separate from the logic above):"
        for issue in ctx.syntax_issues:
            reply += f"\n- line {issue.line}: {issue.message}"
    if notes:
        reply += "\n\nTo read: " + "; ".join(f"{t} > {s}" for t, s in notes)
    return reply


# ----------------------------------------------------------------------------
# Given: the syntax gate (Task 1's idea, with the model proposing the repair)
# ----------------------------------------------------------------------------
REPAIR_PROMPT = """This {language} code does not compile. Fix ONLY these lines, change nothing else
(not even a logic mistake you may notice). Reply with the whole code in one ``` block.

Errors:
{errors}

Code:
{code}"""


def prepare_code(question: str, code: str, language: str, problem, claim: str | None,
                 chat: Callable[[list[dict]], str] | None) -> Context:
    """Build the Context. If the code has syntax errors, ask the model for a repair of ONLY the
    flagged lines and accept it only if verify_repair (Task 1) says so. The repaired copy is
    used for testing; the student's own code is never changed."""
    from tutor.tools.sandbox import check_syntax, verify_repair
    from tutor.tools.stress import extract_code
    ctx = Context(question=question, code=code, language=language, problem=problem, claim=claim,
                  original_code=code)
    issues = check_syntax(code, language)
    if not issues:
        return ctx
    ctx.syntax_issues = issues
    ctx.logic_testable = False
    if chat is None:
        return ctx
    errors = "\n".join(f"line {i.line}: {i.message}" for i in issues)
    prompt = REPAIR_PROMPT.format(language=language, errors=errors, code=numbered(code))
    for _ in range(2):
        repaired = extract_code(chat([{"role": "user", "content": prompt}]))
        repaired = re.sub(r"^\s*\d+  ", "", repaired, flags=re.M) if re.match(r"^\s*1  ", repaired) else repaired
        ok, _ = verify_repair(code, repaired, [i.line for i in issues], language)
        if ok:
            ctx.code, ctx.logic_testable = repaired, True
            break
    return ctx


@dataclass
class Answer:
    reply: str
    agent: AgentResult
    query: str
    notes: list[tuple[str, str]]


def solve_doubt(question: str, code: str, language: str = "python", problem=None,
                claim: str | None = None, chat: Callable[[list[dict]], str] | None = None,
                tools: dict[str, Tool] = TOOLS, search: Callable | None = None) -> Answer:
    """The whole tutor for one doubt. Given (it uses your five functions):
    syntax gate -> agent loop -> notes search with the evidence query -> reply."""
    from tutor.tools.registry import notes_search
    search = search or notes_search
    ctx = prepare_code(question, code, language, problem, claim, chat)
    result = run_agent(ctx, chat, tools)
    query = evidence_query(ctx, result.evidence)
    try:
        notes = [(c.title, c.section) for c, _ in search(query, k=2)]
    except Exception:  # noqa: BLE001  (no notes is better than no reply)
        notes = []
    return Answer(compose_reply(ctx, result.evidence, result.question, notes), result, query, notes)


def ollama_chat(model: str | None = None) -> Callable[[list[dict]], str]:
    """A chat function for the agent, using Week 1's llm.chat with temperature 0. Given.
    With Ollama, set LLM_BASE_URL=http://localhost:11434/v1 and LLM_MODEL=qwen3.5:4b in .env."""
    from tutor import llm

    def chat(messages: list[dict]) -> str:
        reply = llm.chat(messages, model=model, temperature=0.0, max_tokens=600)
        # Thinking models (like qwen3.5) may put their reasoning in <think> tags: drop it.
        return re.sub(r"<think>.*?</think>", "", reply, flags=re.S).strip()
    return chat
