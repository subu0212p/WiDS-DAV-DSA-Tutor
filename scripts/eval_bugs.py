"""Run a tutor on the bug set and save its results (Task 6).

Usage:
    python scripts/eval_bugs.py --mode tools                    # no model, every entry
    python scripts/eval_bugs.py --mode agent --sample           # your agent with Ollama, the 20 sample entries
    python scripts/eval_bugs.py --mode plain --sample           # the model alone reads the code
    python scripts/eval_bugs.py --mode tools --only mentors     # one author's file
    python scripts/eval_bugs.py --mode agent --sample --limit 3 # try 3 entries first
    python scripts/eval_bugs.py --compare                       # the three tutors on the same entries
    python scripts/eval_bugs.py --mode tools --file midterm/hidden/hidden_doubts.jsonl   # another entries file

No model on your laptop? Copy the reference results the mentors made instead of running agent
and plain mode:  benchmark/results/bug_eval_agent.jsonl and bug_eval_plain.jsonl into outputs/.

Each run writes outputs/bug_eval_<mode>.jsonl (one outcome per entry, with the reply) and
reports/tables/bug_eval_<mode>.md (the tables, which you push). --compare writes
reports/tables/bug_eval_compare.md.
"""
import _path  # noqa: F401
import argparse
import json
import time
from pathlib import Path

from tutor import config
from tutor.eval.bug_metrics import (by_doubt_type, compare, compare_table, doubt_type_table,
                                    outcome_from_answer, plain_outcome, score_entry, summarize,
                                    summary_table)
from tutor.problems import load_problem

BUG_SET = config.BENCHMARK_DIR / "bug_set"
SAMPLE = config.BENCHMARK_DIR / "eval_sample.txt"
OUT = Path(config.OUTPUT_DIR)                    # raw results (not uploaded to GitHub)
TABLES = Path(config.ROOT) / "reports" / "tables"  # the tables you push
MODES = ("tools", "agent", "plain")


def load_all_entries(only=None):
    entries = []
    for f in sorted(BUG_SET.glob("*.jsonl")):
        if only and f.stem != only:
            continue
        entries += [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
    return entries


def sample_ids():
    return [line.split("#")[0].strip() for line in SAMPLE.read_text(encoding="utf-8").splitlines()
            if line.split("#")[0].strip()]


def run_one(entry, problem, mode, chat):
    from tutor.agent import solve_doubt
    if mode == "plain":
        return plain_outcome(entry, problem, chat)
    start = time.perf_counter()
    answer = solve_doubt(entry.get("question") or "My code gives a wrong answer. Can you check it?",
                         entry["code"], entry["language"], problem, None,
                         chat if mode == "agent" else None)
    return outcome_from_answer(entry, answer, mode, time.perf_counter() - start)


def score_file(path, entries_by_id):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        outcome = json.loads(line)
        entry = entries_by_id.get(outcome["id"])
        if entry is None:
            continue
        rows.append(score_entry(entry, outcome, load_problem(entry["problem"])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=MODES)
    ap.add_argument("--sample", action="store_true", help="only the entries in benchmark/eval_sample.txt")
    ap.add_argument("--only", help="only one author's file, e.g. mentors")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--model", help="Ollama model name (default: LLM_MODEL from .env)")
    ap.add_argument("--compare", action="store_true", help="compare the saved results of all modes")
    ap.add_argument("--file", help="use the entries in this .jsonl file instead of benchmark/bug_set")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.file:
        entries = [json.loads(line) for line in Path(args.file).read_text(encoding="utf-8").splitlines() if line.strip()]
    else:
        entries = load_all_entries(args.only)
    name = f"bug_eval_{args.mode}" + (f"_{Path(args.file).stem}" if args.file else "")
    by_id = {e["id"]: e for e in entries}

    if args.compare:
        results = {m: score_file(OUT / f"bug_eval_{m}.jsonl", by_id)
                   for m in MODES if (OUT / f"bug_eval_{m}.jsonl").exists()}
        if len(results) < 2:
            raise SystemExit("Run at least two modes first (or copy the reference results into outputs/).")
        common, summaries = compare(results)
        table = "# Three tutors compared\n\n" + compare_table(common, summaries)
        TABLES.mkdir(parents=True, exist_ok=True)
        (TABLES / "bug_eval_compare.md").write_text(table, encoding="utf-8")
        print(table)
        print(f"Saved: {TABLES / 'bug_eval_compare.md'}")
        return
    if not args.mode:
        ap.error("give --mode tools, agent or plain (or --compare)")

    if args.sample:
        wanted = sample_ids()
        entries = [by_id[i] for i in wanted if i in by_id]
        missing = [i for i in wanted if i not in by_id]
        if missing:
            print("Not in the bug set (skipped):", ", ".join(missing))
    entries = entries[: args.limit]
    chat = None
    if args.mode in ("agent", "plain"):
        from tutor.agent import ollama_chat
        chat = ollama_chat(args.model)

    rows = []
    with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as out:
        for i, e in enumerate(entries, 1):
            p = load_problem(e["problem"])
            try:
                outcome = run_one(e, p, args.mode, chat)
            except Exception as ex:  # noqa: BLE001  one broken entry must not stop the evaluation
                outcome = {"id": e["id"], "mode": args.mode, "found_bug": False, "failing_input": None,
                           "too_slow": False, "syntax_lines": [], "question_safe": None, "reply": "",
                           "replies": 0, "seconds": 0.0, "error": f"{type(ex).__name__}: {ex}"}
            out.write(json.dumps(outcome) + "\n")
            out.flush()
            row = score_entry(e, outcome, p)
            rows.append(row)
            print(f"[{i}/{len(entries)}] {e['id']:16s} {e['kind']:17s} {e['doubt_type']:22s} "
                  f"-> {row['box']}{'  (ERROR ' + outcome['error'] + ')' if outcome.get('error') else ''}",
                  flush=True)

    table = (f"# Bug-set evaluation: {args.mode}{' on ' + args.file if args.file else ''}\n\n" + summary_table("Overall", summarize(rows))
             + "\n## By doubt type\n\n" + doubt_type_table(by_doubt_type(rows)))
    TABLES.mkdir(parents=True, exist_ok=True)
    (TABLES / f"{name}.md").write_text(table, encoding="utf-8")
    print("\n" + table)
    print(f"Saved: {TABLES / (name + '.md')} (push this) and {OUT / (name + '.jsonl')} (raw, stays on your laptop)")


if __name__ == "__main__":
    main()
