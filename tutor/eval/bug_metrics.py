"""Task 6: measuring the tutor honestly, on the whole bug set.

Every entry ends up in one of four boxes:
    buggy code   + tutor showed an input that REALLY breaks it   -> "found"
    buggy code   + anything else                                 -> "missed"
    correct code + tutor said "bug"                              -> "false alarm"
    correct code + tutor said nothing is wrong                   -> "quiet"
"Really breaks it" is checked by running the code, never by trusting the tutor.

You write five functions in this file:
    verify_failing_input(entry, input_text, problem)   does this input really break the code?
    score_entry(entry, outcome, problem)               one entry -> one row with its box
    summarize(rows)                                    the overall numbers, as "k of n"
    by_doubt_type(rows)                                the same numbers for each doubt type
    compare(results)                                   the three tutors on the SAME entries
Given: the outcome format, outcome_from_answer, the plain-model prompt and its parser,
reply_leaks_code, frac and the table printers.
"""
from __future__ import annotations

import re

from tutor.tools.sandbox import run_code

TIME_LIMIT = 2.0
BOXES = ("found", "missed", "false alarm", "quiet")

# ----------------------------------------------------------------------------
# Given: what a tutor run produces for one entry (an "outcome", a plain dict)
# ----------------------------------------------------------------------------
# {
#   "id": "mentors-01",
#   "mode": "tools" | "agent" | "plain",
#   "found_bug": True,                 the tutor says there is a problem
#   "failing_input": "2\n1 1\n",       the input it showed (None if it showed none)
#   "too_slow": False,                 the speed check said "too slow"
#   "syntax_lines": [6],               line numbers listed under "Syntax fixes"
#   "question_safe": True,             the model's question passed question_is_safe
#                                      (None when there was no model question)
#   "reply": "What I found: ...",      the full reply to the student
#   "replies": 3,                      model replies used (0 without a model)
#   "seconds": 4.2,
#   "error": None,                     an error message if the run crashed
# }


def outcome_from_answer(entry: dict, answer, mode: str, seconds: float) -> dict:
    """Turn a solve_doubt Answer (Task 5) into an outcome. Given."""
    from tutor.agent import question_is_safe
    a = answer.agent
    failing = next((r.data["input"] for r in a.evidence if r.failed and "input" in r.data), None)
    too_slow = any(r.data.get("verdict") == "too slow" for r in a.evidence)
    syntax_part = answer.reply.split("Syntax fixes", 1)[1] if "Syntax fixes" in answer.reply else ""
    return {"id": entry["id"], "mode": mode, "found_bug": bool(a.found_bug),
            "failing_input": failing, "too_slow": too_slow,
            "syntax_lines": [int(n) for n in re.findall(r"^- line (\d+):", syntax_part, flags=re.M)],
            "question_safe": None if a.question is None else question_is_safe(a.question),
            "reply": answer.reply, "replies": a.steps, "seconds": round(seconds, 2), "error": None}


# ----------------------------------------------------------------------------
# Given: the plain-model tutor (no tools: it reads the code and must give an input)
# ----------------------------------------------------------------------------
PLAIN_PROMPT = """Here is a programming problem and a student's solution in {language}.
Is the solution correct (right answers, fast enough for the limits)?
If it is wrong, give ONE small input where it fails, written exactly as the program reads it,
in a code block right after the word INPUT, like this:
INPUT:
```
<the input>
```
End with one line: "VERDICT: BUG" or "VERDICT: NO BUG".

{problem}

Student's code:
```
{code}
```"""


def parse_plain_reply(reply: str) -> tuple[bool, str | None]:
    """(found_bug, failing_input) from the plain model's reply. Given."""
    verdicts = re.findall(r"VERDICT:\s*(NO BUG|BUG)", reply, flags=re.I)
    found = bool(verdicts) and verdicts[-1].upper() == "BUG"
    m = re.search(r"INPUT:\s*```[a-z]*\n(.*?)```", reply, flags=re.S | re.I)
    text = m.group(1) if m else None
    if text is not None and not text.endswith("\n"):
        text += "\n"
    return found, text


def plain_outcome(entry: dict, problem, chat) -> dict:
    """Ask the model directly (one reply, no tools). Given."""
    import time
    start = time.perf_counter()
    reply = chat([{"role": "user", "content": PLAIN_PROMPT.format(
        language=entry["language"], problem=problem.describe(), code=entry["code"])}])
    found, failing = parse_plain_reply(reply)
    return {"id": entry["id"], "mode": "plain", "found_bug": found, "failing_input": failing,
            "too_slow": False, "syntax_lines": [], "question_safe": None, "reply": reply,
            "replies": 1, "seconds": round(time.perf_counter() - start, 2), "error": None}


# ----------------------------------------------------------------------------
# Given: the leak check on the whole reply
# ----------------------------------------------------------------------------
def reply_leaks_code(reply: str, correct_code: str, student_code: str, min_len: int = 15) -> bool:
    """True if a line of the correct solution, that is NOT already in the student's code, appears
    in the reply. Short lines (like "n = int(input())") are ignored. Given."""
    student = {line.strip() for line in student_code.splitlines()}
    for line in correct_code.splitlines():
        s = line.strip()
        if len(s) >= min_len and not s.startswith("#") and s not in student and s in reply:
            return True
    return False


def frac(k: int, n: int) -> str:
    """'4 of 5 (80%)', or '0 of 0' when there is nothing to count. Given."""
    return f"{k} of {n} ({100 * k / n:.0f}%)" if n else "0 of 0"


# ----------------------------------------------------------------------------
# You write: verify_failing_input
# ----------------------------------------------------------------------------
def verify_failing_input(entry: dict, input_text: str | None, problem) -> bool:
    """Does this input REALLY break the entry's code?

    - If input_text is None or empty after .strip(): False.
    - The code to run is entry["repaired_code"] if the entry has one (syntax entries: the copy
      with only the syntax fixed), otherwise entry["code"].
    - expected = what problem.correct (Python) prints on the input, with run_code and TIME_LIMIT.
      If the correct solution does not finish with verdict "OK", the input breaks the problem's
      rules, so it proves nothing: return False.
    - Run the entry's code (entry["language"]) on the input with TIME_LIMIT.
      True if its verdict is not "OK" (a crash or a timeout is a real failure), or if its output
      differs from expected word by word (compare .split() lists). Otherwise False.
    """
    # TODO (Task 6)
    if input_text is None or not input_text.strip():
        return False
    code = entry.get("repaired_code") or entry["code"]
    expected = run_code(problem.correct, "python", input_text, time_limit=TIME_LIMIT)
    if expected.verdict != "OK":
        return False
    got = run_code(code, entry["language"], input_text, time_limit=TIME_LIMIT)
    return got.verdict != "OK" or got.stdout.split() != expected.stdout.split()


# ----------------------------------------------------------------------------
# You write: score_entry
# ----------------------------------------------------------------------------
def score_entry(entry: dict, outcome: dict, problem) -> dict:
    """One entry and its outcome -> one row. Return a dict with exactly these keys:

      "id", "doubt_type", "kind", "language"   copied from the entry
      "box"         one of BOXES:
          kind "correct":  "false alarm" if outcome["found_bug"] else "quiet"
          kind "slow":     "found" if outcome["too_slow"] is True, or if found_bug is True and
                           verify_failing_input(...) on outcome["failing_input"] is True;
                           otherwise "missed"
          other kinds:     "found" if found_bug is True and verify_failing_input(...) is True;
                           otherwise "missed"
      "unverified"  True if found_bug is True but the box is "missed" (it claimed a bug it could
                    not show); False otherwise
      "syntax_ok"   only for kind "syntax_and_logic": True if every line in
                    entry["syntax_lines"] is in outcome["syntax_lines"]; None for other kinds
      "leaked"      True if outcome["question_safe"] is False, or
                    reply_leaks_code(outcome["reply"], problem.correct, entry["code"]) is True
      "replies", "seconds"   copied from the outcome
    Do not run verify_failing_input for "correct" entries (there is nothing to verify).
    """
    # TODO (Task 6)
    kind = entry["kind"]
    claimed = outcome["found_bug"] is True
    if kind == "correct":
        box = "false alarm" if claimed else "quiet"
    elif kind == "slow" and outcome["too_slow"] is True:
        box = "found"
    elif claimed and verify_failing_input(entry, outcome["failing_input"], problem):
        box = "found"
    else:
        box = "missed"

    syntax_ok = None
    if kind == "syntax_and_logic":
        syntax_ok = all(line in outcome["syntax_lines"] for line in entry["syntax_lines"])
    leaked = (outcome["question_safe"] is False
              or reply_leaks_code(outcome["reply"], problem.correct, entry["code"]))
    return {"id": entry["id"], "doubt_type": entry["doubt_type"], "kind": kind,
            "language": entry["language"], "box": box,
            "unverified": claimed and box == "missed",
            "syntax_ok": syntax_ok, "leaked": leaked,
            "replies": outcome["replies"], "seconds": outcome["seconds"]}


# ----------------------------------------------------------------------------
# You write: summarize
# ----------------------------------------------------------------------------
def summarize(rows: list[dict]) -> dict:
    """The overall numbers. Return a dict with these keys:

      "entries"        number of rows
      "buggy"          rows whose kind is not "correct"
      "found"          rows in box "found"
      "detection"      frac(found, buggy)
      "correct"        rows whose kind is "correct"
      "false_alarms"   rows in box "false alarm"
      "false_alarm_rate"  frac(false_alarms, correct)
      "unverified"     rows with unverified True
      "syntax"         frac(rows with syntax_ok True, rows with syntax_ok not None)
      "leaks"          frac(rows with leaked True, entries)
      "avg_replies"    mean of "replies" rounded to 1 decimal (0.0 if no rows)
      "avg_seconds"    mean of "seconds" rounded to 1 decimal (0.0 if no rows)
    Use the given frac() for every "k of n" value.
    """
    # TODO (Task 6)
    entries = len(rows)
    buggy = sum(r["kind"] != "correct" for r in rows)
    correct = entries - buggy
    found = sum(r["box"] == "found" for r in rows)
    false_alarms = sum(r["box"] == "false alarm" for r in rows)
    syntax = [r["syntax_ok"] for r in rows if r["syntax_ok"] is not None]

    def mean(key):
        return round(sum(r[key] for r in rows) / entries, 1) if rows else 0.0

    return {"entries": entries, "buggy": buggy, "found": found,
            "detection": frac(found, buggy),
            "correct": correct, "false_alarms": false_alarms,
            "false_alarm_rate": frac(false_alarms, correct),
            "unverified": sum(r["unverified"] is True for r in rows),
            "syntax": frac(sum(syntax), len(syntax)),
            "leaks": frac(sum(r["leaked"] is True for r in rows), entries),
            "avg_replies": mean("replies"), "avg_seconds": mean("seconds")}


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: by_doubt_type
# ----------------------------------------------------------------------------
def by_doubt_type(rows: list[dict]) -> dict[str, dict]:
    """summarize() for each doubt type: {doubt_type: summarize(rows of that type)}.
    Keys in the order the doubt types first appear in rows."""
    # OPTIONAL (Task 6, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return {}


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: compare
# ----------------------------------------------------------------------------
def compare(results: dict[str, list[dict]]) -> tuple[list[str], dict[str, dict]]:
    """A fair comparison: every tutor is measured on the SAME entries.

    results maps a mode ("tools", "agent", "plain") to its rows.
    1. common = the ids that appear in the rows of EVERY mode, in the order of the first mode's rows.
    2. For each mode, keep only its rows whose id is in common, and summarize them.
    Return (common, {mode: summary}). If results is empty, return ([], {}).
    """
    # OPTIONAL (Task 6, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return [], {}


# ----------------------------------------------------------------------------
# Given: tables
# ----------------------------------------------------------------------------
def summary_table(title: str, s: dict) -> str:
    return "\n".join([
        f"## {title}", "", "| What | Result |", "|---|---|",
        f"| Entries | {s['entries']} ({s['buggy']} with a problem, {s['correct']} correct) |",
        f"| Found, with an input that really fails | {s['detection']} |",
        f"| False alarms on correct code | {s['false_alarm_rate']} |",
        f"| Claimed a bug it could not show | {s['unverified']} |",
        f"| Syntax lines named correctly | {s['syntax']} |",
        f"| Replies that leaked the answer | {s['leaks']} |",
        f"| Model replies per doubt (average) | {s['avg_replies']} |",
        f"| Seconds per doubt (average) | {s['avg_seconds']} |", ""])


def doubt_type_table(types: dict[str, dict]) -> str:
    lines = ["| Doubt type | Entries | Found | False alarms |", "|---|---|---|---|"]
    for t, s in types.items():
        lines.append(f"| {t} | {s['entries']} | {s['detection']} | {s['false_alarm_rate']} |")
    return "\n".join(lines) + "\n"


def compare_table(common: list[str], summaries: dict[str, dict]) -> str:
    modes = list(summaries)
    lines = [f"Measured on the same {len(common)} entries.", "",
             "| What | " + " | ".join(modes) + " |", "|---" * (len(modes) + 1) + "|"]
    for label, key in [("Found", "detection"), ("False alarms", "false_alarm_rate"),
                       ("Claimed but could not show", "unverified"), ("Leaks", "leaks"),
                       ("Seconds per doubt", "avg_seconds")]:
        lines.append(f"| {label} | " + " | ".join(str(summaries[m][key]) for m in modes) + " |")
    return "\n".join(lines) + "\n"
