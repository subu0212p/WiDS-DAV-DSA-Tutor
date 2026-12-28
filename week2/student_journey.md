# Your path through Week 2 and the midterm

This page follows you from your first command on Day 8 to the form on Day 16. It shows what you build each day, what you run, and how **one piece of data, your own bug-set entry, travels through everything you build**.

---

## The big idea in one sentence

Every task adds one part to the same tutor, and every part is tested on the same thing: **real buggy code with a real student question**.

```
Day 8      Day 9-10      Day 10-11       Day 11        Day 12        Day 13-14       Day 15-16
Task 1  →  Task 2     →  Task 3       →  Task 4     →  Task 5     →  Task 6       →  Midterm
runs       collects      finds the       times the     decides       scores the      one tutor,
code       bugs          failing input   code          and replies   whole tutor     doubts never seen
```

---

> Every task has a **mandatory** part (graded) and an **optional** part (no marks). This journey follows the mandatory path; optional pieces already have a one-line stand-in, so the tutor works without them.

## Day 8. Task 1: the tutor learns to run code

**You run** `python scripts/run_code.py week2/tasks/task1_handson/program1_crash.py`.
**You see** a verdict, `RE`, and the exact line that crashed. Then a C++ program that runs too long: `TLE`. Then a Python file with a missing colon: the syntax check names line and message before anything runs.

**What you built:** a safe way to run any code, and one word (the verdict) that tells the rest of the tutor what happened. Every later task calls your `run_code`.

---

## Day 9 and 10. Task 2: you collect real bugs

You make **4 entries**: 3 logic bugs of different kinds and 1 correct program. If you have time, you can add 2 optional ones: 1 with a syntax error and a logic bug, and 1 slow program. C++ entries are welcome. One entry is a line in your file `benchmark/bug_set/yourname.jsonl`.

What one entry looks like, in plain words:

| Field | Example |
|---|---|
| problem | `pair-sum-count` |
| language | python |
| kind | logic |
| doubt type | fails a hidden test |
| the student's question | "Passes both samples, wrong answer on a hidden test. Why?" |
| what is really wrong | stops early when a number is bigger than k, but numbers can be negative |
| an input that shows it | `2 0` / `5 -5` |
| the code | (the buggy program) |

**You run** `python scripts/add_entry.py ...`. Your checker (the code you write) **runs** the entry against the correct solution and refuses it if the bug is not real. Then you open a **pull request**. After the mentors merge everyone's entries, the class has a test set of about 90 real bugs.

**Why it matters:** from now on, every part of the tutor is tested on these entries, yours included.

---

## Day 10 and 11. Task 3: the tutor finds the hidden test

**You run** `python scripts/stress.py --bug yourname-01`.
**You see** the stress tester try tiny random inputs, find one where your entry's code disagrees with a slow, surely correct version, and **shrink** it:

```
Found by random small inputs after 42 tests, shrunk 4 times, size 2
Input: 2 / 1 1      Expected output: 2      Your code printed: 1
```

For C++ overflow, small numbers are not enough, so a **big values** test uses the largest numbers allowed.

**Your entry, now:** "it has a bug" has become **an input that proves it**.

---

## Day 11. Task 4: the tutor times the code

**You run** `python scripts/speed.py --bug yourname-05` (your slow entry).
**You see** a table of sizes and times, a growth ("O(n^2)"), a predicted time at the biggest input, and a verdict: **too slow**, **fast enough**, or an honest **not sure**.

**Your slow entry, now:** "it gets TLE" has become **numbers that prove it**.

---

## Day 12. Task 5: the tutor gets a brain

**You run** `python scripts/agent.py --bug yourname-01 --show-steps`.
**You see** the whole conversation: the model (Ollama) picks `run_samples`, reads "all pass", picks `stress_test`, reads the failing input, and finishes. Then the reply:

```
What I found:
On the input 2 0 / 5 -5 the expected output is '1', but your code printed '0'.

A question to think about:
Which numbers does your loop look at before it stops?

To read: The edge cases hidden tests love > ...
```

If the code had a syntax error too, its fixes would come **after** the logic part. If your laptop can't run a model, `--no-model` gives the same tools in a fixed order.

**Your entry, now:** a doubt has become **a reply that teaches**: evidence, a question, something to read. No corrected code.

---

## Day 13 and 14. Task 6: you measure the whole tutor

**You run** `python scripts/eval_bugs.py --mode tools`, then agent and plain mode on the 20 sample entries, then `--compare`.
**You see** every entry in one of four boxes (found, missed, false alarm, quiet), and a table:

```
Found, with an input that really fails   11 of 13 (85%)
False alarms on correct code              0 of 2 (0%)
```

**Your entry, now:** it is one row in the class table. If the tutor missed it, you can open its trace and find out why.

---

## Day 15 and 16. The midterm: doubts it has never seen

1. **One tutor.** `python scripts/ask_tutor.py --doubt "..."` answers concept questions with Week 1 (search and sources) and code doubts with Week 2.
2. **One improvement (optional, no marks).** You pick one weakness (notes, leaks, problems outside the pool, LeetCode format), measure it, change the code, measure again.
3. **Hidden doubts.** On Day 14, 10 new doubts appear. Your tutor runs on them; the Task 6 scorer gives the marks.
4. **Report.** One page in your own words. Its link goes in the form's midterm column.

---

## How one entry changes shape, start to finish

```
your question + buggy code                       (Task 2: you wrote it)
      │
      ▼  Task 1   verdict: OK on the samples, compiles fine
      ▼  Task 3   failing input: "2 0 / 5 -5", expected 1, printed 0
      ▼  Task 4   speed: fast enough (so the problem is logic, not speed)
      ▼  Task 5   reply: evidence + one question + notes, logic first
      ▼  Task 6   box: found (the input was run and really fails)
      ▼  Midterm  the same pipeline, on doubts nobody has seen before
```

## Where to get help

- Each task sheet has a "Common problems" table at the end.
- The [glossary](../glossary.md#week-2) explains every new word.
- Post the **full error message** (text, not a photo) and the command you ran in the group.
