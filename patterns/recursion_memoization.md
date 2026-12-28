# Slow recursion and memoization

## Why plain recursion can be exponential
A recursive solution that calls itself 2 or 3 times per step, on overlapping smaller problems, solves the same smaller problem again and again. Fibonacci with fib(n) = fib(n-1) + fib(n-2) makes about 1.6^n calls. Edit distance with three recursive calls per step is even worse. The sign: fast for n = 20, never finishes for n = 50.

## Memoization: remember each answer
Store the answer of each smaller problem the first time you compute it (in a dictionary or an array indexed by the arguments), and return the stored answer next time. Now each different argument is solved once. For edit distance the arguments are (i, j), so there are about |s| × |t| different calls: O(n²) instead of exponential.

## Top-down vs bottom-up
Memoized recursion is "top-down" dynamic programming. "Bottom-up" fills a table from the smallest problems upwards with loops, in an order where every needed answer is already known. Both give the same complexity. Bottom-up avoids Python's recursion limit (about 1000 deep by default) and is usually faster.

## Recursion depth in Python
Deep recursion gives "RecursionError: maximum recursion depth exceeded". `sys.setrecursionlimit` raises the limit, but very deep recursion can still crash Python. Converting to a loop or a bottom-up table is the safer fix.

## How to find the state
Ask: "which values change between recursive calls?" Those are the state, and the memo is indexed by them. If a list is passed in, use an index into it instead of slicing, so the state is small and hashable.

## Common bugs
- Memoizing with a key that does not include every changing argument.
- Using a mutable default argument (`memo={}`) that keeps old answers between test cases.
- Slicing lists in every call (`solve(a[1:])`), which costs O(n) per call and makes the state impossible to memoize.
- Wrong base case, like returning 0 instead of len(t) - j when s runs out.
