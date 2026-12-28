# Task 2: The Bug Set (the test the tutor is graded on)

**Time:** about 4 hours in total (45 minutes reading, 1.5 hours coding the checker, 2 hours writing entries, 15 minutes report)
**Files you edit:** `benchmark/validate_code_sets.py` (Part A) and `benchmark/bug_set/<your-github-username>.jsonl` (Part B, made by a script)
**Tests:** `pytest tests/week2/test_task2_bug_set.py -v` (graded). Optional: `pytest tests/week2/test_task2_bug_set_optional.py -v`
**Marks:** 10 (4 checker tests, 4 your entries, 2 report)
**Mandatory:** `check_logic`, `check_correct`, and 4 entries (3 logic, 1 correct). **Optional (no marks):** `check_syntax_and_logic`, `check_slow`, and one entry of each of those kinds.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task comes now

By Task 6 your tutor will find bugs, and we will ask how good it is. This task builds the test for that, before the tool exists, so the test is fair. Everyone's entries together become the class test set of about 180 programs.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- why we build the test before the tool
- the difference between a logic bug, a syntax problem and a slow solution
- why the test also needs correct code (so a tutor that always says "bug" does not score 100%)
- what makes a bug realistic, and which of the 7 doubt types from the SOPs it belongs to

And you **can build**:
- a checker that proves each entry is honest, using your Task 1 sandbox
- six realistic, checked entries, each with a small input that shows the bug

## What this task is NOT

- You don't find the bugs automatically yet. That is Task 3 (the stress tester). Here you find the failing input by hand.
- You don't write JSON by hand. `scripts/add_entry.py` does it.
- You don't test the tutor yet. That is Task 6.

---

## Step 1: Read (about 45 minutes)

1. My notes: [Making a good bug set](../resources/making_a_good_bug_set.md), all 7 sections.
2. The "Start here" and "Core" links at the end of the notes.

## Step 2, Part A: Write the checker (about 1 hour, plus 30 minutes for the optional checks)

Open `benchmark/validate_code_sets.py`. The checker is split into four small functions, one per kind of entry. Each returns a list of problems in plain words; an empty list means the entry is honest. The docstrings give the exact steps. The helpers (`reference_output`, `random_inputs`, `big_input`, `outputs_match`, `check_fields`, `check_mix`) are given.

| Function | It proves that... | About how long |
|---|---|---|
| `check_logic(entry, problem)` | the code is wrong (or crashes) on `failing_input`, and the input follows the rules | 10 lines |
| `check_syntax_and_logic(entry, problem)` **(optional)** | the code does not compile; the repaired copy passes your `verify_repair` from Task 1; the repaired copy is still wrong | 8 lines |
| `check_slow(entry, problem)` **(optional)** | the code is right on small inputs, and too slow on the big input while the reference is fast | 12 lines |
| `check_correct(entry, problem)` | the code matches the reference on the samples and on 20 random inputs | 8 lines |

Run the tests after each one:

```bash
pytest tests/week2/test_task2_bug_set.py -v -k logic
pytest tests/week2/test_task2_bug_set.py -v -k correct
pytest tests/week2/test_task2_bug_set.py -v
pytest tests/week2/test_task2_bug_set_optional.py -v     # optional: syntax_and_logic and slow
```

**Done when:** all 12 tests in `test_task2_bug_set.py` pass (the last one checks that the mentors' logic and correct entries pass your checker). The tests take about a minute because they really run programs.

## Step 3, Part B: Write your 4 entries (about 1.5 hours, plus the 2 optional ones)

**The mix (checked by a script):**

| How many | Kind | Rule |
|---|---|---|
| 3 | `logic` | three **different** bug types (mandatory) |
| 1 | `correct` | right, but looks a little suspicious (mandatory) |
| 0 or 1 | `syntax_and_logic` | a syntax error and a logic bug in the same program (optional, needs `check_syntax_and_logic`) |
| 0 or 1 | `slow` | right answers, too slow (optional, needs `check_slow`) |

Try to write at least one entry in **C++**. It is not required, but C++ bugs (overflow, out-of-range access) are common in real doubts.

**For each entry:**

1. Copy a correct solution from `problems/<id>/correct.py` (or write your own C++ version) into a scratch file.
2. Make one realistic change (see section 4 of the notes).
3. Find a small input that shows the bug, by hand (section 5 of the notes), and save it in a text file.
4. Add the entry. The script checks it and only saves it if it is honest:

```bash
python scripts/add_entry.py --author yourname --file my_bug.py --problem pair-sum-count \
    --kind logic --bug-type missing_edge_case --doubt fails_hidden_test --input-file fails.txt \
    --description "One sentence: what is wrong, and on what kind of input it shows" \
    --question "The doubt in a student's words, e.g. Passes the samples but fails a hidden test. Why?"
```

Other kinds need one extra option: `--repaired fixed_syntax.py --lines 6` for `syntax_and_logic`, and `--big-n 20000` for `slow` (try the size first with `scripts/make_big_input.py`). Run `python scripts/add_entry.py --help` for all options.

5. When you have your 4 (or up to 6) entries, check the whole file, including the mix rules:

```bash
python benchmark/validate_code_sets.py bug_set/yourname.jsonl
```

**Done when:** it prints "All good."

Write the `description` and `question` yourself. They are short, and they show you understood your own bug.

---

## Step 4: Report (about 15 minutes)

Add the "Task 2" section to `reports/week2.md`, **in your own words**:

1. What I tried first
2. What went wrong or confused me
3. What I did about it (docs, a friend, AI, all fine to mention)
4. One thing I understand now

## What to submit

Step by step, with what your fork must contain: [How to submit](../README.md#how-to-submit).

1. Push your code and `reports/week2.md` to your **public** fork. At the end of the week, fill in the Week 2 response form with your repository link (same form as Week 1).
2. Open a **pull request** to the course repo that adds only your file `benchmark/bug_set/yourname.jsonl`. This is how the class test set is built.

## Marks (10)

| Part | Marks |
|---|---|
| Mandatory checker tests: all 12 in `test_task2_bug_set.py` pass gives 4 (in proportion to tests passed) | 4 |
| Your 4 mandatory entries pass the checker and follow the mix rules (in proportion). Optional entries earn no marks. A mentor also reads them: an entry that is clearly not realistic (a random typo, a bug that fails the samples) can lose at most 1 mark in total. | 4 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas and error messages. Write the checker code and your entries yourself, including the descriptions. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| "failing_input does not follow the problem's input rules" | Check the input format in `problems/<id>/problem.json`. The first line usually has n, and there must be exactly n numbers. |
| "the code gives the right answer on failing_input" | Your input doesn't reach the bug. Try the edge cases in section 5 of the notes. |
| "the repaired copy is not a fair repair" | The repaired copy must differ from the broken one **only** on the lines in `--lines`. Copy the broken file and fix just those lines. |
| "the code finished within the time limit; make big_n bigger" | Raise `--big-n`. For O(n²) Python, 20000 is usually enough; C++ is faster, so try 200000. |
| "big_n is too big: even the reference is too slow" | Lower `--big-n`. |
| My C++ overflow bug is not caught | Check the numbers really go past 2147483647. Two numbers of 10^9 add up to 2×10^9, which still fits; three do not. |
| A `slow` entry is called a logic bug | Your slow code gives a wrong answer on some small input. Fix it: slow entries must be right. |

## Looking ahead

In Task 3 you'll build the stress tester: it finds failing inputs like yours automatically, by comparing the student's code with a brute force on many random inputs. In Task 6 your entries (and everyone else's) become the test that decides how good the tutor is.
