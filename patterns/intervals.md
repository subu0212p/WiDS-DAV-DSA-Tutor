# Intervals: merging and overlapping

## The idea
To merge overlapping intervals, sort them by their start. Then walk through them once, keeping the last merged interval. If the next interval starts before or at the end of the last one, they overlap: stretch the end to the bigger of the two ends. Otherwise start a new merged interval. Sorting costs O(n log n) and the walk is O(n).

## Touching intervals
Intervals like [1, 2] and [2, 3] share the point 2. Whether they count as overlapping depends on the problem statement; in most problems (and in "merge intervals") they must be merged into [1, 3]. That is the difference between comparing start <= last_end and start < last_end.

## Common bugs
- Using `<` instead of `<=` when comparing the next start with the current end, so touching intervals stay separate.
- Setting the end to the new interval's end instead of the bigger of the two ends: [1, 10] then [2, 3] must stay [1, 10].
- Sorting by end instead of start, or not sorting at all.
- Forgetting to add the last merged interval after the loop.
