# Task 3: The Stress Tester (finding the hidden failing test)

**Time:** about 4.5 hours in total (50 minutes reading, 2.5 hours coding, 1 hour trying it on real bugs, 15 minutes report)
**File you edit:** `tutor/tools/stress.py`
**Tests:** `pytest tests/week2/test_task3_stress.py -v` (graded). Optional: `pytest tests/week2/test_task3_stress_optional.py -v`
**Marks:** 10 (8 for the mandatory tests, 2 for the report)
**Mandatory:** `stress_test`, `shrink`. **Optional (no marks):** `big_values_test`, `accept_brute`.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task matters

"It passes the samples but fails a hidden test" is the most common doubt in the student SOPs: 20 of 55. A judge never shows the hidden test. This tool finds one, makes it small, and gives the tutor evidence it can show the student.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- how comparing the student's code with a slow but surely correct brute force, on hundreds of random small inputs, finds a hidden failing test
- why small random inputs find most bugs, and why some bugs (like C++ overflow) need big values instead
- why a failing input of 1 to 3 numbers teaches more than one of 200, and how shrinking gets there
- why the brute force must be checked before we trust it, and what the tutor does when it can't be trusted

And you **can build**:
- `stress_test`: finds a failing input for a Python or C++ program
- `shrink`: makes a failing input as small as possible
- `big_values_test`: catches overflow with the largest allowed numbers
- `accept_brute`: only trusts a brute force that passes every sample test

## What this task is NOT

- It does not find slow code. A slow but correct program gives the right answers, so the stress tester finds nothing. That is Task 4.
- It does not prove code is correct. "Nothing found" is evidence, not proof.
- It does not explain the bug to the student. It finds the evidence; Task 5's agent turns it into a reply.
- You don't write the LLM call, the list of shrink candidates or the LeetCode wrapper. Those are given.

---

## Step 1: Read (about 50 minutes)

1. My notes: [Finding the hidden failing test](../resources/stress_testing.md), all 7 sections.
2. The "Start here" and "Core" links at the end of the notes.

## Step 2: Write the functions (about 1.5 hours, plus 1 hour for the optional ones)

Open `tutor/tools/stress.py`. Each function's docstring gives the exact steps. `check_case` (run one input through both programs), `shrink_candidates`, `find_counterexample`, `get_brute` and `wrap_leetcode` are given.

| Function | What it does | About how long |
|---|---|---|
| `stress_test(code, language, brute, gen, ...)` | Random inputs, small sizes first, until the student's code and the brute force disagree. Stops after 300 tests or 20 seconds. | 12 lines |
| `shrink(case, still_fails, max_tries)` | Keeps replacing the case with the first smaller version that still fails. | 12 lines |
| `big_values_test(code, language, brute, gen, ...)` **(optional)** | A few inputs from `gen.generate_big`. Returns None if the problem has none. | 10 lines |
| `accept_brute(brute, problem)` **(optional)** | Runs the brute force on every sample; says which sample failed and why. | 12 lines |

Run the tests after each one:

```bash
pytest tests/week2/test_task3_stress.py -v -k stress_test
pytest tests/week2/test_task3_stress.py -v -k shrink
pytest tests/week2/test_task3_stress.py -v
pytest tests/week2/test_task3_stress_optional.py -v     # optional: big_values and accept_brute
```

**Done when:** all 12 tests in `test_task3_stress.py` pass. Without the optional `big_values_test`, the tool skips the big-values step; without `accept_brute`, it never uses a model-written brute force. None of them needs Ollama: the tests use a fake LLM. The C++ tests need g++ with sanitizers (Task 1 setup).

## Step 3: Try it on real bugs (about 30 minutes)

Run the whole tool on 1 mentor entry and 1 of your own Task 2 bugs:

```bash
python scripts/stress.py --bug mentors-04      # greedy coins, an "approach" doubt
python scripts/stress.py --bug yourname-01
python scripts/stress.py --bug mentors-02      # optional, needs big_values_test: C++ prefix sums in int
```

For each one, look at: was it found? By random small inputs or by big values? After how many tests? How big was the input after shrinking? How long did it take?

Things to notice:
- `mentors-04`: the greedy coin bug is found on a tiny input (coins 7 and 3, target 9). Could you have guessed that input yourself?
- `mentors-02` (optional): random small inputs find nothing; big values find it. Its shrunk input is still quite big. Why? (Hint: section 4 of the notes, the range queries.)
- Your own bugs: is the input the tool found the same as the `failing_input` you found by hand in Task 2? Smaller? Different?

Optional, if you wrote `accept_brute` and have Ollama running: try the brute-force writer on a pool problem and see if `accept_brute` accepts it:

```bash
python -c "from tutor.problems import load_problem; from tutor.tools.stress import llm_write_brute, accept_brute; p = load_problem('lis-length'); b = llm_write_brute(p); print(b); print(accept_brute(b, p))"
```

This part is not graded separately. Use what you saw in your report.

---

## Step 4: Report (about 15 minutes)

Add the "Task 3" section to `reports/week2.md`, **in your own words**:

1. What I tried first
2. What went wrong or confused me
3. What I did about it (docs, a friend, AI, all fine to mention)
4. One thing I understand now

## What to submit

Step by step, with what your fork must contain: [How to submit](../README.md#how-to-submit).

Push your code and `reports/week2.md` to your **public** fork. At the end of the week, fill in the Week 2 response form with your repository link (same form as Week 1).

## Marks (10)

| Part | Marks |
|---|---|
| Mandatory tests: all 12 in `test_task3_stress.py` pass gives 8 (in proportion to tests passed; skipped C++ tests on a machine without g++ do not count against you, but please use WSL) | 8 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas and error messages. Write the graded code yourself. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| `stress_test` never finds the Kadane bug | Check the sizes: `n = 1 + t * max_n // n_tests`. If n starts big, the small inputs that show the bug (like `1 1`) are rare. |
| Two runs give different inputs | Use `rng = random.Random(seed)` and pass that `rng` to `gen.generate`, not the global `random`. |
| `shrink` runs forever | After a successful step, start again from the top with the new case (`break` out of the for loop). Count every try. |
| `shrink` returns `[0]` | `still_fails` decides, not you. If `[0]` is returned, your loop accepted a candidate without calling `still_fails`. |
| `BruteForceError` | The brute force crashed or was too slow. On a pool problem that means the input is invalid; check your generator use. |
| The C++ test is slow the first time | The first run compiles with sanitizers (about a second). After that the program is cached. |
| `accept_brute` says sample 1 failed but the outputs look the same | Compare with `outputs_match` (word by word), not `==`: a missing newline is not a wrong answer. |

## Looking ahead

Task 4 checks the doubts the stress tester can't: correct but too slow. Task 5's agent decides which tool to use for each doubt, and turns the counterexample you found here into a reply with a guiding question.
