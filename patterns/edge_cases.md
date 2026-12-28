# The edge cases hidden tests love

## Why samples are not enough
Sample tests show the format and one or two normal cases. Hidden tests are written to break wrong solutions, so they focus on the edges. "Passes the samples, fails test 7" almost always means one of the cases below.

## Size edges
n = 1 (a single element), an empty string or empty list if allowed, k = 1 and k = n for windows, the largest n (which tests the speed, not the logic).

## Value edges
All numbers negative (breaks "start the best value at 0"), all numbers equal (breaks strict vs non-strict comparisons), zeros, the largest allowed values (breaks int in C++), and both the smallest and largest possible answer.

## Structure edges
Already sorted, sorted in reverse, all elements the same, duplicates next to each other, intervals that only touch ([1,2] and [2,3]), a graph where the target cannot be reached (answer -1), a graph with one vertex, self-loops and repeated edges.

## How to test them yourself
Write each edge case as a tiny input and work out the right answer by hand before running your code. Better: compare against a brute force on many small random inputs (a stress test). It finds the edge you did not think of.

## Common bugs
- `best = 0` instead of the first element.
- `<` instead of `<=` (or the other way) when equal values are allowed.
- No check for "not found" or "unreachable".
- Reading the input in the wrong format when a line can be empty.
