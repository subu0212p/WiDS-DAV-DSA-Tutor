"""Time a program on random arrays of the sizes you choose (the hand-timing exercise, Task 4).

Usage:
    python scripts/time_it.py week2/tasks/task4_handson/one_loop.py 100000 200000 400000 800000
Each size runs 3 times; the fastest time is printed. Work out the ratios yourself!
"""
import _path  # noqa: F401
import random
import sys

from tutor.problems import load_problem
from tutor.tools.complexity import timed_run

if len(sys.argv) < 3:
    sys.exit(__doc__)
code = open(sys.argv[1], encoding="utf-8").read()
language = "cpp" if sys.argv[1].endswith((".cpp", ".cc")) else "python"
gen = load_problem("max-subarray-sum").gen        # random arrays: "n" then n numbers
print("        n    seconds")
for n in map(int, sys.argv[2:]):
    text = gen.format_input(gen.generate(random.Random(0), n))
    runs = [timed_run(code, language, text, time_limit=30) for _ in range(3)]
    if any(v != "OK" for v, _ in runs):
        print(f"{n:>9}    did not finish ({runs[0][0]})")
        break
    print(f"{n:>9}    {min(s for _, s in runs):.3f}")
