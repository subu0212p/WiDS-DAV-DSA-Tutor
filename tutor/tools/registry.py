"""The tools the agent can use (Task 5). Given: nothing to write here, but read it.

A tool = a name + a description (the model reads it to choose) + a Python function.
Every function gets the Context (the student's code, the problem, what we know so far) plus the
arguments the model chose, and returns a ToolResult:
    text     what the model reads next (the "observation")
    failed   True if this tool SHOWED the student's code is wrong or too slow (the evidence rule
             in agent.py looks for this), False if it showed nothing wrong, None if not relevant
    summary  one short line of evidence for the reply to the student
    data     the raw facts, for our own code

Why does the student's code live in the Context and not in the arguments? If the model had to
copy the code into every tool call, it could "accidentally" fix the bug while copying and then
test the fixed version. Keeping the code out of the model's hands makes that impossible.
"""
from __future__ import annotations

import re

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Context:
    """Everything the agent works on. The tools read it; nothing in it is changed by the model."""
    question: str                   # what the student wrote
    code: str                       # the code to TEST: the student's code, or the scratch copy
                                    # with only the syntax repaired (see agent.prepare_code)
    language: str = "python"
    problem: object = None          # a tutor.problems.Problem, or None if we don't know it
    claim: str | None = None        # the complexity the student claims, if any
    original_code: str = ""         # exactly what the student sent
    syntax_issues: list = field(default_factory=list)   # SyntaxIssue objects from Task 1
    logic_testable: bool = True     # False if the syntax could not be repaired safely


@dataclass
class ToolResult:
    text: str
    failed: bool | None = None
    summary: str = ""
    data: dict = field(default_factory=dict)


@dataclass
class Tool:
    name: str
    description: str
    func: Callable[..., ToolResult]
    args: str = ""                  # the arguments, as the model should write them


def clean_error(text: str) -> str:
    """The useful part of an error message, without the sandbox's own file paths. Given.
    Python: "line 6: IndexError: list index out of range"   (the student's line, the last line)
    C++:    "main.cpp:11:29: runtime error: signed integer overflow: ..."  (the first report)"""
    import re
    text = re.sub(r"/[^\s:\"']*/(main\.(?:py|cpp))", r"\1", text)
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        return ""
    if "Traceback" in text or 'File "main.py"' in text:
        where = re.findall(r'File "main\.py", line (\d+)', text)
        last = lines[-1].strip()
        return f"line {where[-1]}: {last}" if where else last
    for ln in lines:
        if "runtime error" in ln:                       # UBSan already names main.cpp:line:col
            return ln.strip()[:300]
    where = re.search(r"(main\.cpp:\d+)", text)          # the first stack frame in the student's file
    for ln in lines:
        if ln.startswith("Error:") or "ERROR: AddressSanitizer" in ln or "error:" in ln:
            msg = ln.strip()
            return (f"{where.group(1)}: {msg}" if where and "main.cpp" not in msg else msg).rstrip(".")[:300]
    return lines[-1].strip()[:300]


def numbered(code: str) -> str:
    """The code with line numbers, the way the model and the student see it."""
    return "\n".join(f"{i:3}  {line}" for i, line in enumerate(code.splitlines(), 1))


# ----------------------------------------------------------------------------
# The tool functions. Each one turns a tool from Tasks 1 to 4 into text the model can read.
# ----------------------------------------------------------------------------
def run_samples(ctx: Context) -> ToolResult:
    from tutor.tools.sandbox import run_code
    from tutor.tools.stress import outputs_match
    if ctx.problem is None or not ctx.problem.samples:
        return ToolResult("No sample tests are known for this problem.")
    lines, failed_sample = [], None
    for i, s in enumerate(ctx.problem.samples, 1):
        r = run_code(ctx.code, ctx.language, s["input"], time_limit=ctx.problem.time_limit)
        ok = r.verdict == "OK" and outputs_match(s["output"], r.stdout)
        lines.append(f"Sample {i}: {'PASS' if ok else 'FAIL'} (verdict {r.verdict})")
        if not ok and failed_sample is None:
            got = r.stdout.strip() if r.verdict == "OK" else clean_error(r.stderr)
            failed_sample = (s["input"], s["output"], got, r.verdict)
    if failed_sample:
        inp, exp, got, verdict = failed_sample
        if verdict != "OK":
            what = f"ended with {verdict}: {got}"
        else:   # several lines: show them as lines, not as one string with \n inside
            what = f"printed\n{got}\n" if "\n" in got else f"printed {got!r}"
        lines.append(f"First failing sample input:\n{inp}Expected: {exp.strip()}\nThe code {what}")
        shown = f"\n{exp.strip()}\n" if "\n" in exp.strip() else f" {exp.strip()!r}, "
        return ToolResult("\n".join(lines), True,
                          f"On the sample input\n{inp.strip()}\nthe expected output is"
                          f"{shown}but your code {what.rstrip()}.",
                          {"input": inp, "expected": exp, "got": got, "verdict": verdict})
    return ToolResult("\n".join(lines), False, "Your code passes all the sample tests.")


def stress_test(ctx: Context) -> ToolResult:
    from tutor.tools.stress import BruteForceError, case_size, find_counterexample, get_brute
    if ctx.problem is None:
        return ToolResult("Can't stress test: the problem is not in our problem pool, so there is "
                          "no input generator for it.")
    try:
        brute = get_brute(ctx.problem)
        cex = find_counterexample(ctx.code, ctx.language, brute, ctx.problem.gen)
    except BruteForceError as e:
        return ToolResult(f"Can't stress test: {e}")
    if cex is None:
        return ToolResult("Stress test: no failing input found in the random tests and the big-values "
                          "test. That is evidence the code is right, not proof.", False,
                          "Your code matched a brute-force solution on hundreds of random small inputs.")
    if cex.verdict == "OK":
        what = f"printed\n{cex.got.strip()}" if "\n" in cex.got.strip() else f"printed {cex.got.strip()!r}"
    else:
        what = f"ended with {cex.verdict}: {clean_error(cex.got)}"
    expected = cex.expected.strip()
    expected = f"\n{expected}\n" if "\n" in expected else f" {expected!r}, "
    return ToolResult(f"Stress test FOUND a failing input ({cex.found_by}, after {cex.tests_run} "
                      f"tests, shrunk to size {case_size(cex.case)}):\n"
                      + (cex.describe() if cex.verdict == "OK" else
                         f"Input:\n{cex.input.strip()}\nExpected output:\n{cex.expected.strip()}\n"
                         f"Your code {what}"), True,
                      f"On the input\n{cex.input.strip()}\nthe expected output is"
                      f"{expected}but your code {what}.",
                      {"input": cex.input, "expected": cex.expected, "got": cex.got,
                       "verdict": cex.verdict, "case": cex.case, "found_by": cex.found_by})


def speed_check(ctx: Context) -> ToolResult:
    from tutor.tools.complexity import check_speed, describe_speed
    if ctx.problem is None or not getattr(ctx.problem, "max_n", None):
        return ToolResult("Can't check the speed: the biggest input size of this problem is unknown.")
    r = check_speed(ctx.code, ctx.language, ctx.problem, claim=ctx.claim)
    text = describe_speed(r, ctx.problem.max_n, ctx.claim)
    failed = {"too slow": True, "fast enough": False}.get(r["verdict"])
    return ToolResult(f"Speed check verdict: {r['verdict'].upper()}. {text}", failed, text, r)


def search_notes(ctx: Context, query: str = "") -> ToolResult:
    """The Week 1 retriever over CP-Algorithms plus the pattern notes in patterns/."""
    hits = notes_search(query or ctx.question, k=3)
    if not hits:
        return ToolResult("The notes search found nothing.")
    text = "\n\n".join(f"[{c.title} > {c.section}]\n{c.text[:600]}" for c, _ in hits)
    return ToolResult(text, None, "", {"hits": [(c.title, c.section) for c, _ in hits]})


_RETRIEVER = None


def notes_search(query: str, k: int = 3):
    """Search CP-Algorithms (data/corpus.jsonl from Week 1) and the pattern notes. Given."""
    global _RETRIEVER
    if _RETRIEVER is None:
        from tutor.patterns import load_pattern_chunks
        from tutor.retrievers import make_retriever
        try:
            from tutor.corpus import load_corpus
            chunks = load_corpus()
        except FileNotFoundError:
            chunks = []          # no Week 1 corpus built: search only the pattern notes
        chunks = [c for c in chunks if not is_link_list(c.text)]
        _RETRIEVER = make_retriever("bm25", chunks + load_pattern_chunks())
    return _RETRIEVER.search(query, k=k)


def is_link_list(text: str, min_lines: int = 3) -> bool:
    """True for a chunk that is mostly a list of links (a "Practice problems" section that slipped
    past the Week 1 noise filter, for example "Practise Problems" in knapsack.md). Given.
    A chunk with a code block is always kept; chunks shorter than min_lines are kept.
    A link line is a list item that is just a link, maybe with a few words after it."""
    if "```" in text:
        return False
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) < min_lines:
        return False
    link_line = re.compile(r"[-*]\s*\[[^\]]*\]\([^)]*\).{0,40}")
    links = sum(1 for ln in lines if link_line.fullmatch(ln))
    return links / len(lines) > 0.5


TOOLS: dict[str, Tool] = {t.name: t for t in [
    Tool("run_samples", "Run the code on the problem's sample tests. Quick; a good first step.",
         run_samples),
    Tool("stress_test", "Compare the code with a slow, surely-correct solution on hundreds of small "
         "random inputs and some inputs with huge numbers. Finds the input for 'wrong answer on a "
         "hidden test', crashes and overflow. Takes up to about 30 seconds.", stress_test),
    Tool("speed_check", "Time the code at growing input sizes and predict the time at the biggest "
         "allowed input. Use it for 'Time Limit Exceeded' or 'too slow' doubts.", speed_check),
    Tool("search_notes", "Search the course notes for a concept, for example 'prefix sums' or "
         "'memoization'.", search_notes, '{"query": "..."}'),
]}


def describe_tools(tools: dict[str, Tool]) -> str:
    """The tool list for the prompt, one per line."""
    return "\n".join(f"- {t.name}: {t.description}" + (f' Arguments: {t.args}' if t.args else
                                                      " Arguments: {}") for t in tools.values())


def truncate(text: str, limit: int = 1500) -> str:
    """Keep observations short: small models get confused by long ones."""
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + f"\n...[{len(text) - 2 * half} characters cut]...\n" + text[-half:]


def call_tool(tools: dict[str, Tool], name: str, args: dict, ctx: Context) -> ToolResult:
    """Call a tool by name and NEVER raise: every mistake becomes text the model can read."""
    if name not in tools:
        return ToolResult(f"ERROR: unknown tool '{name}'. Available: {', '.join(tools)}, finish")
    if not isinstance(args, dict):
        return ToolResult("ERROR: args must be a JSON object, like {}")
    import inspect
    params = inspect.signature(tools[name].func).parameters
    if not any(v.kind == v.VAR_KEYWORD for v in params.values()):
        unknown = [k for k in args if k not in params or k == "ctx"]
        args = {k: v for k, v in args.items() if k not in unknown}
    else:
        unknown = []
    try:
        result = tools[name].func(ctx, **args)
    except Exception as e:  # noqa: BLE001  (we really do want to catch everything here)
        return ToolResult(f"ERROR: {type(e).__name__}: {e}")
    result.text = truncate(result.text)
    if unknown:   # small models invent arguments: run the tool anyway and tell the model
        result.text = (f"(Note: {name} does not take {', '.join(unknown)}; I ignored "
                       f"{'it' if len(unknown) == 1 else 'them'}.)\n" + result.text)
    return result
