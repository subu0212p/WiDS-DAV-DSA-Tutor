# Sliding window and two pointers

## The idea
Many array problems ask about contiguous parts (subarrays or substrings). Instead of checking every start and end (O(n²)), keep a "window" between two indices, left and right. Move right forward to add an element, and move left forward to remove one. Each index moves at most n times, so the whole thing is O(n).

## Fixed-size window
For "the best sum of k numbers in a row": compute the first window, then for each step add the new element and subtract the one that left. Remember to compare the FIRST window too, and start the best value from that first window, not from 0, so negative numbers work.

## Variable-size window
For "the longest part with a property" or "the shortest part with sum at least S": move right one step at a time, and while the window breaks the rule, move left forward. This only works when shrinking the window can only help (the property is "monotone"). For example it works for "sum ≤ S" when all numbers are non-negative.

## When two pointers do NOT work
If the array has negative numbers, growing the window can make the sum smaller, so "shrink while the sum is too big" is no longer correct. "Count subarrays with sum exactly k" with negative numbers needs prefix sums and a hash map instead, not a sliding window. This is a very common reason for "passes the samples, fails a hidden test".

## Two pointers on a sorted array
For "is there a pair with sum k" in a sorted array: one pointer at each end. If the sum is too small, move the left pointer right; if too big, move the right pointer left. O(n) after sorting.

## Common bugs
- Off by one in the window size: removing the element at `i - k` one step too late, so the window has k + 1 elements.
- Starting `best` at 0, which is wrong when every window sum is negative.
- Forgetting to check the window after the loop ends.
- Using a sliding window when the array can have negative numbers.
