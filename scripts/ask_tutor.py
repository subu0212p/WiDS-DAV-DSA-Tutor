"""The whole tutor, Weeks 1 and 2 together (Midterm Part 1).

Usage:
    python scripts/ask_tutor.py --doubt "Why does Dijkstra fail with negative edges?"
    python scripts/ask_tutor.py --doubt "Fails test 7, why?" --file mine.py --problem max-subarray-sum
    python scripts/ask_tutor.py --doubt "It crashes" --file mine.cpp            # language from the code
    python scripts/ask_tutor.py --doubt "..." --no-model                         # no Ollama
"""
import _path  # noqa: F401
import argparse
from pathlib import Path

from tutor.main import answer, real_pieces, route
from tutor.problems import load_problem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doubt", required=True)
    ap.add_argument("--file", help="the student's code (leave out for a concept question)")
    ap.add_argument("--problem", help="a problem id from problems/, if the code is for one")
    ap.add_argument("--model")
    ap.add_argument("--no-model", action="store_true")
    args = ap.parse_args()

    code = Path(args.file).read_text(encoding="utf-8") if args.file else None
    problem = load_problem(args.problem) if args.problem else None
    chat, solve, rag, search = real_pieces(args.model, args.no_model)
    print(f"(route: {route(args.doubt, code)})\n")
    print(answer(args.doubt, code, None, problem, chat, solve, rag, search))


if __name__ == "__main__":
    main()
