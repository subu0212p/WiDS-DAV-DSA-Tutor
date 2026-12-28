# The Problem Pool

Fifteen classic DSA problems that everything in Week 2 runs on: the stress tester, the complexity checker, the agent and the bug set. They were written by the mentors, and every `correct.py` was checked against its `brute.py` on hundreds of random inputs.

| id | Problem | Reference complexity |
|---|---|---|
| `balanced-brackets` | Balanced brackets | O(n) |
| `count-inversions` | Count inversions | O(n log n) |
| `count-islands` | Count islands in a 0/1 grid | O(r · c) |
| `edit-distance` | Edit distance | O(\|s\| · \|t\|) |
| `first-occurrence` | First occurrence in a sorted array | O(n) (reading input; the search is O(log n)) |
| `knapsack-01` | 0/1 knapsack | O(n · W) |
| `lis-length` | Longest strictly increasing subsequence | O(n log n) |
| `max-subarray-sum` | Maximum subarray sum | O(n) |
| `merge-intervals` | Merge intervals | O(n log n) |
| `min-coins` | Minimum number of coins | O(n · S) |
| `next-greater` | Next greater element | O(n) |
| `pair-sum-count` | Count pairs with a given sum | O(n) |
| `range-sum-queries` | Range sum queries (prefix sums) | O(n + q) |
| `shortest-path` | Shortest path, non-negative weights | O((n + m) log n) |
| `sliding-window-max` | Sliding window maximum | O(n) |

`python scripts/stress.py --list` prints the same list.

## What's in each folder

| File | What it is |
|---|---|
| `problem.json` | the statement, input/output format, constraints, sample tests and the reference complexity |
| `correct.py` | a correct, efficient solution. Students inject bugs into a copy of this (Task 2) |
| `brute.py` | a slow but **obviously correct** solution: the stress tester's answer key (Task 3) |
| `gen.py` | the random test generator (see below) |

Every program reads from stdin and prints to stdout. Each input has exactly **one** correct output, so outputs can be compared token by token.

## The generator (`gen.py`)

```python
def generate(rng, n):      # a random test case as a Python object, of size about n
def format_input(case):    # that object as the text a program reads from stdin
def is_valid(case):        # does the case follow the problem's rules?
```

Why a Python object and not text? So the stress tester can **shrink** it (remove list elements, make numbers smaller) and then turn it back into text. `is_valid` stops shrinking from producing inputs the problem says can't happen (like an empty array when n ≥ 1).

Generators use **small values on purpose** (e.g. −10..10): duplicates, zeros and negatives are where bugs live. The same `generate(rng, n)` with a big n makes the inputs for the complexity checker.

A few brute forces are exponential (`lis-length`, `knapsack-01`, `edit-distance`), so keep `max_n` around 8 when you stress test those.

## Adding a problem (mentors, or ⭐ for students)

1. Make a new folder with the four files.
2. Check the brute force against the correct solution on many random inputs (both must agree, and both must pass the samples).
3. Make sure every case `generate` returns passes `is_valid`.
