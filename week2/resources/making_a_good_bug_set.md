# Making a Good Bug Set

Notes for [Task 2](../tasks/task2_bug_set.md). Reading time: about 30 minutes, plus about 15 minutes for the links at the end.

**Watch first (short video):** [Mutation Testing](https://www.youtube.com/watch?v=KdweKeg40JI) from TU Delft's software testing course. The examples are in Java, but the idea is the same as ours: plant small, realistic bugs on purpose and check whether your tests catch them.

*What to notice:* in the video a "mutant" is a copy of the code with one small change (division turned into multiplication). In our project each bug entry is a mutant of a correct solution, and the tutor is the test that is being tested: a good tutor catches the mutant. The video's first example is a test with no check in it, which passes whatever the code does. A tutor that never really runs the code and always says "looks fine" is the same kind of useless test. The part about coverage (statement, branch, path) is not needed for this task. One thing the video does not cover is the opposite mistake, a tutor that calls everything wrong. That is why your bug set also has one correct entry.

| Section | Topic |
|---|---|
| 1 | Why the test comes before the tool |
| 2 | The 4 kinds of entry |
| 3 | The 7 kinds of doubt (from the student SOPs) |
| 4 | What makes a bug realistic |
| 5 | Finding the input that shows the bug, by hand |
| 6 | Why correct entries matter |
| 7 | The entry format and the checker |
| Extra | Mutation testing: bugs made by a program (optional reading) |

---

## 1. Why the test comes before the tool

In Week 1 you wrote questions for the concept set **before** you built the retriever. That way, when the retriever was finished, you could measure it honestly on questions it had never seen. Week 2 works the same way.

By the end of the week the tutor will be able to find bugs. In Task 6 we will ask: **how good is it?** To answer that, we need a pile of programs where we already know the truth: "this one has a bug, and this input shows it", "this one is correct". That pile is the bug set.

- If we write the test after the tool, we unconsciously write bugs the tool already catches. The score looks great and means nothing.
- If everyone writes 4 entries, the class has about 120 entries plus the mentors' 15. That is enough to say things like "the tutor finds 80% of off-by-one bugs but only 40% of overflow bugs".

Each entry also has a `question` field: the message a student would send with the code. Task 5's agent reads it, and Task 6 feeds every entry to the agent as if a real student had asked.

---

## 2. The 4 kinds of entry

| Kind | What it is | Mentor example |
|---|---|---|
| `logic` | The code compiles and runs, but gives a wrong answer or crashes on some input | `mentors-01`: Kadane that never starts a longer subarray at the first number. It passes both samples, but on `2 -1 2` it gives 2, the answer is 3 |
| `syntax_and_logic` | The code does not compile, **and** after fixing only the syntax it still has a logic bug | `mentors-09`: merge intervals with a missing `:`, and `<` where `<=` is needed |
| `slow` | Right answers, but too slow for the biggest inputs | `mentors-11`: maximum subarray with two loops, O(n²) |
| `correct` | Right, and fast enough, but written differently from the reference | `mentors-14`: binary search with `hi = n - 1`, which looks wrong but is not |

Why `syntax_and_logic`? Task 1 taught that the tutor fixes syntax on a private copy and then looks for the logic bug. This kind of entry tests exactly that. The entry carries the repaired copy too, and the checker makes sure that copy changed only the broken lines (with your `verify_repair` from Task 1).

---

## 3. The 7 kinds of doubt (from the student SOPs)

We read 91 SOPs from this course. 55 described a real moment of being stuck. They fall into 7 kinds. Every entry gets one of these as its `doubt_type`, so in Task 6 we can say how well the tutor does on each kind.

| `doubt_type` | How many SOPs | What the student says (made-up example in the same style) | Mentor example |
|---|---|---|---|
| `fails_hidden_test` | 20 | "Passes the samples, wrong answer on a hidden test." | `mentors-01`, `mentors-03` |
| `approach` | 12 | "I take the biggest coin each time. Is the idea itself wrong?" | `mentors-04` |
| `too_slow` | 7 | "Right answer, but Time Limit Exceeded." | `mentors-11`, `mentors-12` |
| `why_it_works` | 6 | "It got accepted, but I don't see why it is correct." | `mentors-14`, `mentors-15` |
| `recursion_or_pointers` | 5 | "I get lost in the recursion / I don't know when to move the pointer." | `mentors-06`, `mentors-13` |
| `crash` | 3 | "IndexError on the first sample." | `mentors-05` |
| `wants_hints` | 2 | "Just give me a hint, not the answer." | `mentors-07` |

`fails_hidden_test` is by far the most common. That is why the stress tester (Task 3) is the most important tool this week.

---

## 4. What makes a bug realistic

A good entry is a mistake a real student would make while trying hard. These are the common ones:

| `bug_type` | What it looks like | Example |
|---|---|---|
| `off_by_one` | A loop or index one step too far or too short | `range(n - 1)` instead of `range(n)`; `pre[r] - pre[l]` instead of `pre[l - 1]` |
| `wrong_comparison` | `<` instead of `<=`, or the other way | merge intervals that do not merge touching intervals |
| `wrong_init` | A wrong starting value | `best = 0` instead of the first number; `dist = 0` instead of infinity |
| `wrong_base_case` | The recursion or DP starts from the wrong value | `dp[0] = 1` where it should be 0 |
| `missing_edge_case` | Forgets n = 1, an empty stack, an empty string, all equal numbers | `while a[stack[-1]] < x` with no check that the stack is non-empty |
| `overflow` | (C++) a sum that does not fit in `int` | three numbers of 10^9 added in an `int` |
| `wrong_update` | Updates things in the wrong order | adding a number to the dictionary before counting its pairs |
| `wrong_approach` | The idea is wrong, not just one line | greedy coins where DP is needed |
| `other` | Anything else real (explain it in the description) | |

**Not realistic, so please don't:**
- random typos in the middle of the logic (`a[i] + 7`)
- deleting half the program
- a `fails_hidden_test` entry whose code already fails the sample tests (a student would notice that before asking). Run your code on the samples first. For `crash` and `wants_hints` a failing sample is fine, as long as the question says so (see `mentors-05` and `mentors-07`). A `syntax_and_logic` entry never ran, so the student cannot know.
- changing the output format

A good test: could you imagine yourself writing this bug at 1 a.m. before a contest? If yes, it's realistic.

The Core link below (Codeforces, "Common mistakes") has about 20 more real examples, mostly in C++. It's a good place to find your C++ entry.

---

## 5. Finding the input that shows the bug, by hand

For `logic` and `syntax_and_logic` entries you must give a `failing_input`: an input where your bug gives a different answer from the correct solution.

Try these first. Bugs hide at the edges:
- the smallest case: n = 1, an empty string, k = 1
- all numbers negative, all equal, or already sorted
- duplicates (`1 1`) and touching ranges (`[1,2]` and `[2,3]`)
- the biggest values allowed (for C++ overflow: 10^9)

Then run both programs on it and compare:

```bash
python scripts/run_code.py my_bug.py --input "3\n-3 -1 -2"
python scripts/run_code.py problems/max-subarray-sum/correct.py --input "3\n-3 -1 -2"
```

Keep the input **small**. A failing input of 3 numbers teaches the student something; one of 200 numbers does not. (In Task 3 you'll build a tool that finds and shrinks these inputs automatically. For now, do it by hand, so you know what the tool is doing.)

For `slow` entries you give `big_n` instead: the size of a big random input. `scripts/make_big_input.py` prints that input so you can try it.

---

## 6. Why correct entries matter

Imagine a tutor that says "there is a bug" for every program it sees. On a set made only of buggy programs it would score 100%. Useless.

So we also need correct programs and measure two numbers (Task 6 does this properly):
- **detection rate**: of the buggy entries, how many did the tutor catch?
- **false alarm rate**: of the correct entries, how many did the tutor wrongly call buggy?

A good tutor has a high detection rate **and** a low false alarm rate. Your `correct` entry should look a little suspicious (like `hi = n - 1`), so that a careless tutor is tempted to call it wrong.

---

## 7. The entry format and the checker

Each entry is one line of JSON in `benchmark/bug_set/<your-github-username>.jsonl`. You don't write the JSON by hand: `scripts/add_entry.py` builds it from your files and checks it before saving.

| Field | Needed for | What to write |
|---|---|---|
| `id`, `author` | all | made by the script (`yourname-01`, ...) |
| `problem` | all | a folder name from `problems/` |
| `language` | all | `python` or `cpp` (from the file ending) |
| `kind` | all | `logic`, `syntax_and_logic`, `slow` or `correct` |
| `doubt_type` | all | one of the 7 in section 3 |
| `description` | all | one sentence, **in your own words**: what is wrong (or why it is right) |
| `question` | all | what the student would type to the tutor |
| `code` | all | the whole program |
| `bug_type` | logic, syntax_and_logic | one of the types in section 4 |
| `failing_input` | logic, syntax_and_logic | the small input that shows the bug |
| `repaired_code`, `syntax_lines` | syntax_and_logic | the copy with only the syntax fixed, and the broken line numbers |
| `big_n` | slow | the size of the big input |

What the checker proves (you write these checks in Part A of the task):

| Kind | The checker makes sure that... |
|---|---|
| `logic` | the input follows the rules (the reference accepts it), and the code is wrong or crashes on it |
| `syntax_and_logic` | the code does not compile; the repaired copy changed only `syntax_lines` and compiles; the repaired copy is still wrong on the input |
| `slow` | the code is right on 5 small random inputs; on the big input the reference finishes in 2 seconds and the code does not |
| `correct` | the code matches the reference on the samples and on 20 random inputs |

---

## Extra (optional reading, no marks): mutation testing

You made your bugs by hand. Software engineers also make them **automatically**. A small program takes correct code and makes many copies, each with one tiny change, called a **mutant**:

| Change | Example |
|---|---|
| flip a comparison | `<` becomes `<=` |
| add or drop a 1 | `range(n)` becomes `range(n - 1)` |
| change a constant | `best = a[0]` becomes `best = 0` |
| swap min and max | `min(x, y)` becomes `max(x, y)` |

Then they run their tests on every mutant. A mutant the tests catch is **killed**. A mutant that passes every test **survived**, which means one of two things:
- it is an **equivalent mutant**: the change does not change the behaviour (for example `hi = n` vs `hi = n - 1` in `mentors-14`), so it is not a bug at all, or
- the tests are too weak to notice a real bug.

This is a classic way to measure "how good are my tests?", and it is the same question Task 6 asks about our tutor. Why don't we use mutants for our bug set? Most mutants are bugs no student would write (`max` swapped for `min` at random), and our test should look like real doubts. The question "is this survivor equivalent, or a real bug we can't catch?" is still a good one to think about.

Read more: https://en.wikipedia.org/wiki/Mutation_testing

---

## Links

**Start here**
- The mentor entries: `benchmark/bug_set/mentors.jsonl`. Read `mentors-01`, `mentors-09` and `mentors-11` (one of each kind). Show one nicely with `python scripts/show_entry.py mentors-01`.

**Core**
- Codeforces, "Common Mistakes in Competitive Programming and How to Avoid Them": https://codeforces.com/blog/entry/111217 (about 20 real mistakes with code, beginner friendly, in C++)

**Optional**
- DebugBench, a research test set of 4,253 bugs in C++, Java and Python, built the same way at a larger scale: https://arxiv.org/abs/2401.04621 (read the abstract and look at the table of bug types)
