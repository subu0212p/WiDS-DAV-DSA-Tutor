"""Print the big input that the checker uses for a slow entry, so you can try your code on it.

Usage:
    python scripts/make_big_input.py max-subarray-sum 20000 > big.txt
    python scripts/run_code.py my_slow.py --input-file big.txt
What the size means depends on the problem (see its gen.py); for arrays it is the length.
"""
import _path  # noqa: F401
import sys

from benchmark.validate_code_sets import big_input
from tutor.problems import load_problem

if len(sys.argv) != 3:
    sys.exit(__doc__)
sys.stdout.write(big_input(load_problem(sys.argv[1]), int(sys.argv[2])))
