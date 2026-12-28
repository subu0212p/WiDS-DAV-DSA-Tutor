# Task 6: Measuring the Tutor

**Time:** about 4 hours in total (45 minutes reading and the hand exercise, 1.5 hours coding, 1.5 hours of runs, mostly waiting, 15 minutes report)
**File you edit:** `tutor/eval/bug_metrics.py`
**Tests:** `pytest tests/week2/test_task6_eval.py -v` (graded). Optional: `pytest tests/week2/test_task6_eval_optional.py -v`
**Marks:** 10 (8 for the mandatory tests, 2 for the report)
**Mandatory:** `verify_failing_input`, `score_entry`, `summarize`, and the tools-only table. **Optional (no marks):** `by_doubt_type`, `compare`, and the agent and plain-model runs.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task matters

Everyone's tutor "works on the examples". This task finds out how well it really works, on the whole class bug set, with every claim checked by running code. The tables you make here are the starting point of Week 3: every improvement next week is measured against them.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- why a bug counts as found only when the tutor's input is run and really fails
- the four boxes (found, missed, false alarm, quiet), and why detection and false alarm rate must be read together
- why results are written as "k of n", and why one or two entries prove nothing
- why tutors must be compared on the same entries
- one real weakness of your tutor, with an entry from your results as proof

And you **can build**:
- `verify_failing_input`: does this input really break the code?
- `score_entry`: one entry and the tutor's outcome become one row, with its box
- `summarize` and `by_doubt_type`: the numbers, overall and for each doubt type
- `compare`: the three tutors on the same entries

## What this task is NOT

- It does not improve the tutor. It measures it. Improving comes in Week 3.
- It does not judge the quality of the explanation or the notes. Each number measures one thing only.
- It is not a competition between students. Everyone runs on the same entries so that tables can be compared, not ranked.

---

## Step 1: Read and score by hand (about 45 minutes)

1. Do **section 0** of the notes first: [Measuring the tutor honestly](../resources/measuring_the_tutor.md). Score the six replies in `week2/tasks/task6_handson/six_replies.md` by hand.
2. Watch the "Start here" video, then read the rest of the notes and the "Core" link.

## Step 2: Write the functions (about 1 hour, plus 20 minutes for the optional ones)

Open `tutor/eval/bug_metrics.py`. The docstrings give the exact steps. Given: the outcome format, `outcome_from_answer`, the plain-model prompt and its parser, `reply_leaks_code`, `frac` and the table printers.

| Function | What it does | About how long |
|---|---|---|
| `verify_failing_input(entry, input_text, problem)` | Runs the correct solution and the entry's code on the input; true only if the entry's code really fails. | 10 lines |
| `score_entry(entry, outcome, problem)` | Picks the box and fills the row. | 20 lines |
| `summarize(rows)` | Counts, rates as "k of n", averages. | 15 lines |
| `by_doubt_type(rows)` **(optional)** | `summarize` for each doubt type. | 5 lines |
| `compare(results)` **(optional)** | Keeps only the entries every tutor ran, then summarizes each. | 8 lines |

```bash
pytest tests/week2/test_task6_eval.py -v -k verify
pytest tests/week2/test_task6_eval.py -v -k score
pytest tests/week2/test_task6_eval.py -v -k summarize
pytest tests/week2/test_task6_eval.py -v
pytest tests/week2/test_task6_eval_optional.py -v       # optional: by_doubt_type and compare
```

**Done when:** all 15 tests in `test_task6_eval.py` pass. The tutor outcomes in the tests are made up, so they need no model and run in a few seconds.

## Step 3: Run the tutor (about 30 minutes, mostly waiting)

First pull the latest course repo, so you have everyone's merged bug-set entries.

```bash
python scripts/eval_bugs.py --mode tools                 # mandatory: every entry, no model (about 7 s per entry)
```

Optional, to compare three tutors (needs `compare`, and Ollama or the reference results):

```bash
python scripts/eval_bugs.py --mode agent --sample --limit 3   # check that Ollama works
python scripts/eval_bugs.py --mode agent --sample        # the 20 sample entries
python scripts/eval_bugs.py --mode plain --sample        # the model alone, same 20 entries
python scripts/eval_bugs.py --compare                    # the three tutors on the same entries
```

**No model on your laptop?** Skip the two Ollama runs and copy the mentors' reference results instead (see `benchmark/results/README.md`). You lose no marks for this.

Then open `outputs/bug_eval_tools.jsonl` (or the agent one, if you ran it) and look at the rows:
- Find **one miss**. What did the tutor try? Why did it not find the bug?
- Find **one false alarm**, if there is one. What made it say "bug"?
- (Optional runs) Does the agent beat tools alone? On which doubt types? Is it worth the extra seconds?
- (Optional runs) How often did the plain model claim a bug it could not show?

This part is not graded separately. Use what you saw in your report.

---

## Step 4: Report (about 15 minutes)

Add the "Task 6" section to `reports/week2.md`, **in your own words**:

1. What I tried first
2. What went wrong or confused me
3. What I did about it (docs, a friend, AI, all fine to mention)
4. One thing I understand now

## What to submit

Step by step, with what your fork must contain: [How to submit](../README.md#how-to-submit).

Push your code, `reports/week2.md` and the tools table `reports/tables/bug_eval_tools.md` (plus `bug_eval_agent.md` and `bug_eval_compare.md` if you did the optional runs). The scripts save the tables there because the `outputs/` folder is never uploaded to GitHub to your **public** fork. At the end of the week, fill in the Week 2 response form with your repository link (same form as Week 1).

## Marks (10)

| Part | Marks |
|---|---|
| Mandatory tests: all 15 in `test_task6_eval.py` pass gives 8 (in proportion to tests passed) | 8 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas and error messages. Write the graded code yourself. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| Every `verify_failing_input` test fails with NotImplementedError | It runs code with your Task 1 `run_code`. Finish Task 1 first. |
| `verify_failing_input` says True for an input with letters | Run the correct solution first. If it does not finish with "OK", the input breaks the rules: return False. |
| A syntax entry is never "found" in tools mode | That is expected: without a model nobody repairs the syntax. Compare with agent mode. |
| `score_entry` gives "found" for a correct entry | Correct entries can only be "false alarm" or "quiet". Check the kind first. |
| `summarize` crashes on an empty list | Use `frac` (it handles 0 of 0) and return 0.0 for the averages when there are no rows. |
| `compare` shows different numbers of entries per tutor | Keep only the ids that are in every mode's rows. |
| Tools mode takes very long | It runs a full stress test and speed check per entry. Use `--only mentors` to try it first. |
| `Not in the bug set (skipped)` | Pull the latest course repo; the sample list may name class entries you don't have yet. |

## Looking ahead

Week 3 adds a router for the 7 doubt types, a hint ladder, a stronger leak guard and better search. Every change is measured with the tables you made here, so you will see exactly what each idea is worth.
