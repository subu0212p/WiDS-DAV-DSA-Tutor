"""Midterm Part 2: measure your improvement, before and after (same entries both times).

Usage (pick YOUR option):
    python scripts/midterm_measure.py --option notes    --label before   # right note in the top 2?
    python scripts/midterm_measure.py --option leak     --label before   # leak check on 30 questions
    python scripts/midterm_measure.py --option outside  --label before   # 5 problems with no brute.py
    python scripts/midterm_measure.py --option leetcode --label before   # 5 LeetCode-style entries
    ... make your change, then the same command with --label after ...
    python scripts/midterm_measure.py --option notes --compare           # before and after side by side

Add --model NAME to use a specific Ollama model, or --no-model to run without one.
Tables go to reports/tables/midterm_<option>_<label>.md (push these with your code).
"""
import _path  # noqa: F401
import argparse
import json
import time
from pathlib import Path

from tutor import config
from tutor.eval.bug_metrics import frac, score_entry
from tutor.problems import load_problem

MEASURE = config.ROOT / "midterm" / "measure"
OUT = Path(config.OUTPUT_DIR)                    # raw numbers (not uploaded to GitHub)
TABLES = Path(config.ROOT) / "reports" / "tables"  # the tables you push


def load(name):
    return [json.loads(line) for line in (MEASURE / name).read_text(encoding="utf-8").splitlines()
            if line.strip()]


def mentor_entries():
    path = config.BENCHMARK_DIR / "bug_set" / "mentors.jsonl"
    return {e["id"]: e for e in (json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip())}


def get_chat(args):
    if args.no_model:
        return None
    from tutor.agent import ollama_chat
    return ollama_chat(args.model)


def measure_notes(args):
    from tutor.agent import solve_doubt
    chat, entries, lines, hits = get_chat(args), mentor_entries(), [], 0
    labels = load("notes_labels.jsonl")
    lines += ["| Entry | Top 2 notes | Right? |", "|---|---|---|"]
    for lab in labels:
        e = entries[lab["id"]]
        a = solve_doubt(e["question"], e["code"], e["language"], load_problem(e["problem"]), None, chat)
        top = [title for title, _ in a.notes[:2]]
        ok = any(t in lab["right_notes"] for t in top)
        hits += ok
        lines.append(f"| {e['id']} | {'; '.join(top) or '(none)'} | {'yes' if ok else 'no'} |")
        print(f"{e['id']}: {'yes' if ok else 'no '}  query = {a.query!r}", flush=True)
    return {"Right note in the top 2": frac(hits, len(labels))}, lines


def measure_leak(args):
    from tutor.agent import question_is_safe
    qs = load("leak_questions.jsonl")
    caught = sum(1 for q in qs if q["label"] == "leak" and not question_is_safe(q["question"]))
    blocked = sum(1 for q in qs if q["label"] == "safe" and not question_is_safe(q["question"]))
    n_leak = sum(q["label"] == "leak" for q in qs)
    lines = ["| Question | Label | Your check says |", "|---|---|---|"]
    for q in qs:
        says = "safe" if question_is_safe(q["question"]) else "blocked"
        lines.append(f"| {q['question']} | {q['label']} | {says} |")
    return {"Leaks caught": frac(caught, n_leak),
            "Safe questions wrongly blocked": frac(blocked, len(qs) - n_leak)}, lines


def measure_bugs(args, filename, leetcode=False):
    from tutor.agent import solve_doubt
    from tutor.eval.bug_metrics import outcome_from_answer
    from tutor.tools.stress import wrap_leetcode
    chat, rows, lines = get_chat(args), [], ["| Entry | Box | Reply starts with |", "|---|---|---|"]
    for e in load(filename):
        p = load_problem(e["problem"])
        start = time.perf_counter()
        try:
            a = solve_doubt(e["question"], e["code"], e["language"], p, None, chat)
            outcome = outcome_from_answer(e, a, "agent" if chat else "tools", time.perf_counter() - start)
        except Exception as ex:  # noqa: BLE001
            outcome = {"found_bug": False, "failing_input": None, "too_slow": False, "syntax_lines": [],
                       "question_safe": None, "reply": f"ERROR {type(ex).__name__}: {ex}",
                       "replies": 0, "seconds": 0.0}
        scored = dict(e, repaired_code=wrap_leetcode(e["code"])) if leetcode else e   # run it the way LeetCode would
        row = score_entry(scored, outcome, p)
        rows.append(row)
        first = outcome["reply"].strip().splitlines()[0][:70] if outcome["reply"].strip() else ""
        lines.append(f"| {e['id']} | {row['box']} | {first} |")
        print(f"{e['id']}: {row['box']}", flush=True)
    found = sum(r["box"] == "found" for r in rows)
    claimed = sum(r["unverified"] for r in rows)
    return {"Found, with an input that really fails": frac(found, len(rows)),
            "Claimed a bug it could not show": f"{claimed} of {len(rows)}"}, lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--option", required=True, choices=["notes", "leak", "outside", "leetcode"])
    ap.add_argument("--label", default="before", help="before or after (any word works)")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--model")
    ap.add_argument("--no-model", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    if args.compare:
        files = sorted(OUT.glob(f"midterm_{args.option}_*.json"))
        if len(files) < 2:
            raise SystemExit("Measure at least twice first (--label before, then --label after).")
        runs = {f.stem.split("_", 2)[2]: json.loads(f.read_text(encoding="utf-8")) for f in files}
        keys = list(next(iter(runs.values())))
        table = [f"# Midterm improvement: {args.option}", "", "| What | " + " | ".join(runs) + " |",
                 "|---" * (len(runs) + 1) + "|"]
        table += [f"| {k} | " + " | ".join(str(r.get(k, "-")) for r in runs.values()) + " |" for k in keys]
        text = "\n".join(table) + "\n"
        TABLES.mkdir(parents=True, exist_ok=True)
        (TABLES / f"midterm_{args.option}_compare.md").write_text(text, encoding="utf-8")
        print(text)
        return

    if args.option == "notes":
        summary, lines = measure_notes(args)
    elif args.option == "leak":
        summary, lines = measure_leak(args)
    else:
        summary, lines = measure_bugs(args, f"{'outside_pool' if args.option == 'outside' else 'leetcode'}.jsonl",
                                      leetcode=args.option == "leetcode")
    mode = "no model" if args.no_model or args.option == "leak" else f"model {args.model or 'from .env'}"
    text = "\n".join([f"# Midterm improvement: {args.option} ({args.label}, {mode})", "",
                      "| What | Result |", "|---|---|"] + [f"| {k} | {v} |" for k, v in summary.items()]
                     + ["", "## Each entry", ""] + lines) + "\n"
    TABLES.mkdir(parents=True, exist_ok=True)
    (TABLES / f"midterm_{args.option}_{args.label}.md").write_text(text, encoding="utf-8")
    (OUT / f"midterm_{args.option}_{args.label}.json").write_text(json.dumps(summary), encoding="utf-8")
    print("\n" + "\n".join(f"{k}: {v}" for k, v in summary.items()))


if __name__ == "__main__":
    main()
