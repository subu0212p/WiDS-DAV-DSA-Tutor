# Task 4: The Speed Checker (is it fast enough?)

**Time:** about 4 hours in total (45 minutes reading and the timing exercise, 2 hours coding, 1 hour trying it, 15 minutes report)
**File you edit:** `tutor/tools/complexity.py`
**Tests:** `pytest tests/week2/test_task4_speed.py -v` (graded). Optional: `pytest tests/week2/test_task4_speed_optional.py -v`
**Marks:** 10 (8 for the mandatory tests, 2 for the report)
**Mandatory:** `measure`, `loglog_slope`, `check_speed`. **Optional (no marks):** `predict_seconds`.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task matters

Slow code gives right answers, so the stress tester (Task 3) can't see it. But "Time Limit Exceeded" and "my recursion hangs" are real doubts in the SOPs. This tool times the code, sees how fast the time grows, and predicts the time at the biggest input.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- how to read a problem's limits as a speed target (n up to 2×10^5 means about O(n log n) or better), and why Python's targets are tighter
- how timing at doubling sizes shows the growth: ×2 means O(n), ×4 means O(n²)
- why timings are noisy, and why we repeat runs, keep the fastest, look at the trend and leave margins
- why exponential recursion looks like "fine at n = 64, hangs at n = 128"

And you **can build**:
- `measure`: times a program at growing sizes and stops early when it gets too slow
- `loglog_slope` and `predict_seconds`: turn timings into a growth and a predicted time
- `check_speed`: says "too slow", "fast enough" or "not sure", with the evidence

## What this task is NOT

- It does not find wrong answers. That is Task 3.
- It does not tell O(n) from O(n log n). On a real laptop that difference is smaller than the noise, so they share one name.
- It does not rewrite the student's code. It gives evidence; the agent (Task 5) and later the hint ladder (Week 3) decide what to say.

---

## Step 1: Read and time by hand (about 45 minutes)

1. Do **section 0** of the notes first: [Is it fast enough?](../resources/is_it_fast_enough.md). Time the three programs in `week2/tasks/task4_handson/` and work out the ratios yourself.
2. Then read the rest of the notes, and the "Start here" and "Core" links at the end.

## Step 2: Write the functions (about 1.5 hours, plus 20 minutes for the optional one)

Open `tutor/tools/complexity.py`. The docstrings give the exact steps. Given: `timed_run` (one run; C++ built like a judge builds it), `size_plan`, the slope ranges (`growth_from_slope`), `needed_growth`, `normalize_claim` and `describe_speed`.

| Function | What it does | About how long |
|---|---|---|
| `measure(code, language, gen, sizes, ...)` | Times each size 3 times and keeps the fastest; stops at the first size that doesn't finish. | 15 lines |
| `loglog_slope(points)` | Skips runs under 0.1 s, fits a straight line through (log n, log seconds), returns its slope. | 8 lines |
| `predict_seconds(points, slope, n)` **(optional)** | The measured time if n was measured, otherwise the trend from the last point. | 8 lines |
| `check_speed(code, language, problem, claim)` | Puts it together and decides the verdict with the margins from the docstring. | 15 lines |

Run the tests after each one:

```bash
pytest tests/week2/test_task4_speed.py -v -k measure
pytest tests/week2/test_task4_speed.py -v -k slope
pytest tests/week2/test_task4_speed.py -v -k check_speed
pytest tests/week2/test_task4_speed.py -v
pytest tests/week2/test_task4_speed_optional.py -v      # optional: predict_seconds
```

**Done when:** all 12 tests in `test_task4_speed.py` pass. (The `check_speed` tests use a ready-made `predict_seconds`, so they grade your `check_speed` alone. In the real tool, without your own `predict_seconds`, there is no prediction and the verdict is "not sure" unless a size does not finish.) Most of them use made-up timings, so they are fast and give the same result on every laptop. The last one really times one loop against two loops, with wide margins.

## Step 3: Try it (about 30 minutes)

Run the tool on 2 slow mentor entries:

```bash
python scripts/speed.py --bug mentors-11 --claim "O(n)"   # Python, two loops
python scripts/speed.py --bug mentors-13                  # Python, recursion with no memo
```

Optional, if you have time: `mentors-12` (C++, two loops), `mentors-14` (correct binary search), and your own slow entry if you made one in Task 2.

For each one, look at the table of timings, the slope, the growth name and the verdict. Things to notice:
- `mentors-12` (optional) is C++. At which n does it stop, compared with the Python version `mentors-11`? What does that tell you about the speed of the two languages?
- `mentors-13` has no slope at all. How does the tool still know it's exponential?
- Run `mentors-11` twice. Is the slope exactly the same? Is the verdict?

This part is not graded separately. Use what you saw in your report.

---

## Step 4: Report (about 15 minutes)

Add the "Task 4" section to `reports/week2.md`, **in your own words**:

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
| Mandatory tests: all 12 in `test_task4_speed.py` pass gives 8 (in proportion to tests passed) | 8 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas and error messages. Write the graded code yourself. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| `test_measure_keeps_the_fastest...` fails | Keep `min(times)`, not the average or the last one. |
| `measure` makes a new input for every repeat | Make ONE input per size, before the repeats. Otherwise you time different inputs. |
| The slope is about 0.1 for two loops | You didn't skip runs under `MIN_SECONDS`. Start-up time hides the real growth. |
| `loglog_slope` test says "not a plain float" | Return `float(...)` around the numpy result. |
| `predict_seconds` gives a huge number for fast code | If n was measured, return the measured time. Only predict for sizes you didn't time. |
| Everything says "too slow" on my laptop | Close other heavy programs and run again. If it still happens, tell your mentor which test. |
| C++ program says CE in `speed.py` | The timing build has no sanitizers but still needs valid code; run it through `scripts/run_code.py` first. |

## Looking ahead

Task 5's agent decides, for each doubt, whether to call the stress tester (Task 3), the speed checker (this task) or both. It then turns their evidence into one reply.
