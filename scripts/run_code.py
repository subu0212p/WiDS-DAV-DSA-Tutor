"""Run a program (Python or C++) in the sandbox and print the verdict.

Usage:
    python scripts/run_code.py my_solution.py                     # type the input, end with Ctrl-D
    python scripts/run_code.py my_solution.py --input "3\n1 2 3"
    python scripts/run_code.py my_solution.cpp --input-file in.txt --time-limit 1
    python scripts/run_code.py broken.py --syntax-only            # only check that it compiles
The language is taken from the file ending (.py or .cpp).
"""
import _path  # noqa: F401
import argparse
import sys

from tutor.tools.sandbox import check_syntax, run_code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--input", help="the stdin text; use \\n for new lines")
    ap.add_argument("--input-file")
    ap.add_argument("--time-limit", type=float, default=2.0)
    ap.add_argument("--memory-mb", type=int, default=256)
    ap.add_argument("--syntax-only", action="store_true")
    args = ap.parse_args()

    language = "cpp" if args.file.endswith((".cpp", ".cc")) else "python"
    code = open(args.file, encoding="utf-8").read()
    if args.syntax_only:
        issues = check_syntax(code, language)
        print("No syntax problems." if not issues else
              "\n".join(f"line {i.line}: {i.message}" for i in issues))
        return
    if args.input is not None:
        stdin = args.input.replace("\\n", "\n")
    elif args.input_file:
        stdin = open(args.input_file, encoding="utf-8").read()
    else:
        stdin = sys.stdin.read()
    r = run_code(code, language, stdin, time_limit=args.time_limit, memory_mb=args.memory_mb)
    print(f"Verdict: {r.verdict}   time: {r.seconds:.3f} s   exit code: {r.returncode}")
    print("--- stdout ---")
    print(r.stdout, end="" if r.stdout.endswith("\n") else "\n")
    if r.stderr:
        print("--- stderr ---")
        print(r.stderr)


if __name__ == "__main__":
    main()
