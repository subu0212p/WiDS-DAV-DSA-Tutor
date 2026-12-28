# Backtracking: choose, explore, undo

## The idea
Backtracking builds a solution step by step (place a queen, pick a number, choose a letter) and, at each step, tries every choice that is still allowed. After exploring a choice it UNDOES it and tries the next. It is the standard way to list all permutations, subsets, combinations, N-queens placements, or sudoku fillings.

## The three steps
For each choice: (1) choose: add it to the current partial solution and mark it used; (2) explore: recurse to the next step; (3) undo: remove it and unmark it. Forgetting step 3 is the most common bug: later branches then see leftovers of earlier ones, and answers go missing or repeat.

## Saving a solution
When a complete solution is reached, save a COPY (`result.append(path[:])` in Python). Appending the list itself saves a reference that later changes, so all saved answers end up identical (often empty).

## Pruning
Stop exploring a branch as soon as it cannot lead to a solution: a queen attacked, a sum already too big, too few elements left. Good pruning is the difference between instant and hopeless.

## Counting N-queens
Place one queen per row. Keep three sets: used columns, used "row - col" diagonals and used "row + col" diagonals. For n = 4 there are 2 solutions, for n = 8 there are 92. If the count is 0 or too big, check the diagonal formulas and the undo step.

## Common bugs
- Not undoing the choice after the recursive call.
- Saving the path itself instead of a copy.
- Wrong base case: checking for a full solution one step too early or too late.
- Duplicates in the answer when the input has equal elements (sort and skip equal neighbours at the same depth).
