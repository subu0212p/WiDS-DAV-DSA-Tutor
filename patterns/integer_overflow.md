# Integer overflow in C++ (int vs long long)

## What overflow is
An `int` in C++ holds numbers from -2147483648 to 2147483647 (about 2.1 × 10^9). If a calculation goes past that, the result does not fit and wraps around to a wrong (often negative) number. In C++ this is "undefined behaviour": the program may print garbage, crash, or seem fine on your laptop and fail on the judge. Python integers never overflow, which is why Python solutions do not have this bug.

## When it happens
- Adding up many numbers: three numbers of 10^9 already pass the limit. Prefix sums, running totals, sums of a window.
- Multiplying: `a * b` with a and b around 10^5 gives 10^10.
- Distances in graphs: a path of several heavy edges (weights up to 10^9).
- The middle of a binary search: `(lo + hi) / 2` when lo and hi are near 2 × 10^9.
- Counting pairs: n up to 2 × 10^5 gives about 2 × 10^10 pairs.
The danger sign is a limit like "|a_i| ≤ 10^9" together with sums or products.

## How to spot it
- The code is right for small inputs and wrong (often a negative answer) for big values.
- With `-fsanitize=undefined` the program stops with "runtime error: signed integer overflow" and the line number. The tutor compiles C++ with this flag.
- Estimate the biggest possible value of each variable from the limits. If it can pass 2 × 10^9, it needs a bigger type.

## The idea of the fix
Use a 64-bit type (`long long`, up to about 9.2 × 10^18) for every variable that can grow big, and make sure the calculation itself happens in 64 bits: in `long long s = a + b;` with `int a, b`, the addition still happens in `int`. Converting one operand first, or storing the inputs as `long long`, avoids this.

## Common bugs
- The total is `long long`, but the array or the prefix sum array is `int`.
- `const int INF = 1e9;` as "infinity", then `dist + w` overflows.
- Multiplying two `int`s and storing into a `long long` (too late).
- Using `int` for the answer of a counting problem.
