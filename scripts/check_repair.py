"""Check a syntax repair with verify_repair.

Usage:
    python scripts/check_repair.py original.py repaired.py --lines 7
    python scripts/check_repair.py original.cpp repaired.cpp --lines 5 9
"""
import _path  # noqa: F401
import argparse

from tutor.tools.sandbox import verify_repair


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original")
    ap.add_argument("repaired")
    ap.add_argument("--lines", type=int, nargs="+", required=True, help="the flagged line numbers")
    args = ap.parse_args()
    language = "cpp" if args.original.endswith((".cpp", ".cc")) else "python"
    original = open(args.original, encoding="utf-8").read()
    repaired = open(args.repaired, encoding="utf-8").read()
    ok, reason = verify_repair(original, repaired, args.lines, language)
    print(("ACCEPTED: " if ok else "REJECTED: ") + reason)


if __name__ == "__main__":
    main()
