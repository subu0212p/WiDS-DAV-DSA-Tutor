# Binary search bounds, mid, and binary search on the answer

## The invariant
Every binary search keeps a range [lo, hi] (or [lo, hi)) where the answer must be. Each step looks at mid and throws away half. Decide the invariant first ("the answer is always in [lo, hi]"), then every line follows from it. Most bugs come from mixing two different invariants.

## First position with a[i] ≥ x
With lo = 0 and hi = n (hi = n means "not found"): while lo < hi, mid = (lo + hi) // 2; if a[mid] < x then lo = mid + 1, else hi = mid. At the end lo is the first index with a[i] ≥ x. Check `lo < n and a[lo] == x` to see if x is really there. Using `<=` instead of `<` gives the first position with a[i] > x instead.

## Infinite loops
If the update can leave the range unchanged (for example lo = mid when mid == lo), the loop never ends. With mid rounded down, always use lo = mid + 1 or hi = mid. With lo = mid you need mid rounded up: (lo + hi + 1) // 2.

## Binary search on the answer
When the question is "the smallest value that works" and "works" is monotone (if capacity C is enough, any bigger capacity is too), binary search over the VALUE: check(mid) is true or false. Ship packages within D days, minimum largest sum, and similar problems work this way. Get the bounds right: the smallest possible answer and the largest possible answer.

## mid overflow
In C++ or Java, `(lo + hi) / 2` can overflow when lo and hi are near 2 × 10^9. `lo + (hi - lo) / 2` avoids it. Python has no overflow.

## Common bugs
- `hi = n - 1` with a "not found means n" check, or the other way round.
- `<=` vs `<` in the comparison, finding the last copy instead of the first.
- Forgetting the final check that the found element is really x.
- A check function that is not monotone, so binary search does not apply.
