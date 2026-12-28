"""Ask the tutor about a piece of code. It runs tools before it answers.

Usage:
    python scripts/agent.py --bug mentors-01                  # an entry from the bug set, its own question
    python scripts/agent.py --bug mentors-01 --no-model       # no Ollama: the fixed fallback plan
    python scripts/agent.py --problem lis-length --file mine.py --doubt "Why wrong answer on test 5?"
    python scripts/agent.py --file mine.cpp --doubt "It crashes" --problem next-greater --show-steps

The language comes from the file ending (.py or .cpp). With a model, set in .env:
    LLM_BASE_URL=http://localhost:11434/v1
    LLM_MODEL=qwen3.5:4b          (or the model that suits your laptop, see the setup guide)
Every run is saved to outputs/traces/agent.jsonl. Read the traces: they are your Task 5 evidence.
"""
import _path  # noqa: F401
import argparse
import json
import time
from pathlib import Path

from tutor.agent import ollama_chat, solve_doubt
from tutor.problems import load_problem
from stress import load_bug


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bug", help="an entry id, e.g. mentors-01")
    ap.add_argument("--problem", help="a problem id from problems/ (leave out if it is not in the pool)")
    ap.add_argument("--file", help="the student's code, .py or .cpp")
    ap.add_argument("--doubt", help="the student's question (for --bug the entry's own question is used)")
    ap.add_argument("--claim", help="the student's claimed complexity, e.g. 'O(n log n)'")
    ap.add_argument("--model", help="Ollama model name (default: LLM_MODEL from .env)")
    ap.add_argument("--no-model", action="store_true", help="run without a model (fallback plan only)")
    ap.add_argument("--show-steps", action="store_true", help="print every model reply and tool result")
    args = ap.parse_args()

    if args.bug:
        entry = load_bug(args.bug)
        code, language, problem_id = entry["code"], entry["language"], entry["problem"]
        doubt = args.doubt or entry.get("question") or "My code gives a wrong answer. Can you check it?"
    elif args.file:
        code = Path(args.file).read_text(encoding="utf-8")
        language = "cpp" if args.file.endswith((".cpp", ".cc")) else "python"
        problem_id = args.problem
        doubt = args.doubt or "My code gives a wrong answer. Can you check it?"
    else:
        ap.error("give --bug ID, or --file (and usually --problem)")

    problem = load_problem(problem_id) if problem_id else None
    chat = None if args.no_model else ollama_chat(args.model)

    start = time.time()
    answer = solve_doubt(doubt, code, language, problem, args.claim, chat)
    seconds = time.time() - start
    a = answer.agent

    if args.show_steps:
        for m in a.transcript[2:]:
            who = "MODEL" if m["role"] == "assistant" else "TOOL / CHECK"
            print(f"--- {who} ---\n{m['content']}\n")
    print("Doubt:", doubt)
    print(f"Tools used: {', '.join(a.tools_used) or 'none'}   model replies: {a.steps}   "
          f"retries: {a.retries}   fallback: {'yes' if a.used_fallback else 'no'}   {seconds:.1f} s")
    print("Notes query:", answer.query)
    print("\n========== REPLY TO THE STUDENT ==========")
    print(answer.reply)

    out = Path("outputs/traces")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "agent.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"bug": args.bug, "file": args.file, "doubt": doubt,
                            "model": None if chat is None else (args.model or "default"),
                            "tools_used": a.tools_used, "steps": a.steps, "retries": a.retries,
                            "used_fallback": a.used_fallback, "found_bug": a.found_bug,
                            "question": a.question, "query": answer.query, "reply": answer.reply,
                            "transcript": a.transcript, "seconds": round(seconds, 1)}) + "\n")


if __name__ == "__main__":
    main()
