# Midterm report

Name: Subodh Patel
Roll number: 24b2509
Improvement option (A, B, C or D): none (Part 2 is optional)

Repository: https://github.com/subu0212p/WiDS-DAV-DSA-Tutor

## 1. How my tutor answered one doubt

I picked `hidden-07`. The student solves longest increasing subsequence by counting the places where the next number is bigger. It passes the samples but fails later, and they only want a hint.

1. `route` saw that there was code, so the doubt went to the code path, not to the notes search alone.
2. The syntax check found no problem.
3. I run without a model, so the tutor used its fixed plan. The sample tests passed, then the stress test found a failing input. It stopped there and skipped the speed check.
4. It searched the notes and wrote the reply. All of it took 6.81 seconds.

```
What I found:
On the input
4
0 1 0 1
the expected output is '2', but your code printed '3'.

A question to think about:
Trace your code by hand on this input. At which step does it first differ from what you expected?

To read: Longest increasing subsequence > Introduction + Solution in O(n^2) with dynamic programming; Introduction to Dynamic Programming > Classic Dynamic Programming Problems
```

The input is small enough to trace by hand: the numbers go up twice, so the code prints 3, but the longest increasing subsequence is 0, 1. The reply gives evidence and a question, not the fix, which is what the student asked for. (I shortened the two note titles.)

On all 10 hidden doubts it found 7 of 8 bugs (88%), with 0 of 2 false alarms and 0 of 10 leaked answers, at 9.2 seconds per doubt on average.

## 2. My improvement and its numbers

I skipped the optional Part 2, so this is one weakness I saw: the notes under "To read" are often off topic.

- `hidden-03` is a binary search that crashes. The tutor suggested Suffix Array and Suffix Automaton.
- `hidden-04` is about counting inversions with two loops. The tutor suggested the 15 Puzzle Game.
- `hidden-09` counts pairs with a given sum. The tutor suggested advanced segment trees.

The search query is only the problem title plus the student's own words. It does not use what the tools found, so a common word like "first occurrence" pulls in the wrong article. I would build the query from the evidence instead: for example, an IndexError would add "index out of range edge case". I have not made or measured this change.

## 3. One failure I could not fix

`hidden-10` was the only miss. The code has a syntax error (a bracket on line 9 is never closed) and also a logic bug with equal numbers. The tutor named the right line, but said it could not check the logic yet.

The reason is that the tools can only test code that runs. Repairing the syntax on a private copy needs a language model, and I ran without one. The same thing happened in Week 2, where both entries of this kind (`mentors-09` and `mentors-10`) were missed. So in this mode it misses every doubt that has both problems: 0 of 3 so far.

## 4. What I would try next

I would add a local model for the syntax repair, together with the check that a repair changes only the flagged lines (`verify_repair`). Without that check, the model could quietly fix the logic bug too, and the tutor would test a different program from the student's.

To measure it, I would run the same entries before and after. The main number is how many of the 3 syntax-and-logic entries are found, which is 0 of 3 today. I would also check that false alarms stay at 0 of 5 on the correct entries, and compare the seconds per doubt. Three entries are very few, so I would want more of them before trusting the result. The hidden doubts are no longer unseen, so I would also need new ones for a fair final test.
