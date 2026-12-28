# Task 1: Running Code Safely (the sandbox)

**Time:** about 4 hours in total (1 hour reading, 2 hours coding, 1 hour practice and report)
**File you edit:** `tutor/tools/sandbox.py`
**Tests:** `pytest tests/week2/test_task1_sandbox.py -v` (graded). Optional: `pytest tests/week2/test_task1_sandbox_optional.py -v`
**Marks:** 10 (8 for the mandatory tests, 2 for the report)
**Mandatory:** `check_syntax`, `classify`, `run_code`. **Optional (no marks):** `verify_repair`.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task comes first

Every later tool this week runs the student's code through the one function you write here. So it must never hang, never crash the tutor, and always say exactly what happened.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- why the student's code runs as a separate program with limits, and never inside the tutor
- the verdicts OK, CE, RE, TLE, MLE and OLE, and what usually causes each
- why "OK" does not mean "correct"
- why a syntax problem and a logic problem are handled separately, and why a syntax repair must change only the flagged lines
- what the C++ sanitizer flags catch that plain C++ misses

And you **can build**:
- a function that runs Python or C++ code with limits and returns a verdict
- a syntax checker for both languages that gives the line number
- a checker that accepts or rejects a proposed syntax repair

## What this task is NOT

- It does not decide if the answer is right. That is Task 3.
- It does not protect against someone trying to break out on purpose. Docker and isolate are reading only.
- You do not write the C++ compile step or the limit code. Those are given; you call them.

---

## Step 1: Read (about 1 hour)

1. My notes: [Running code safely](../resources/running_code_safely.md), all 8 sections.
2. The links marked "Start here" and "Core" at the end of the notes. The "Optional" links are only if you are curious.

## Step 2: Set up C++ (about 15 minutes)

Follow **"Week 2: C++ and Windows"** in [the setup guide](../../setup/setup_guide.md). At the end, the sanitizer test there must print a "runtime error" line. Windows users need WSL for this.

## Step 3: Write the functions (about 1.5 hours, plus 30 minutes if you do the optional one)

Open `tutor/tools/sandbox.py`. Each function has a docstring with the exact steps. The parts marked "Given" are already written for you.

| Function | What it does | About how long |
|---|---|---|
| `check_syntax(code, language)` | Finds syntax problems without running the code. Python: `compile()`. C++: `g++ -fsyntax-only`. Returns a list of (line, message). | 20 lines |
| `classify(returncode, stderr, timed_out)` | Turns how the program ended into one verdict word. The order of the checks matters (see the docstring). | 15 lines |
| `run_code(code, language, input_text, ...)` | Runs the code in a fresh temp folder with limits and returns a `RunResult`. Uses the other functions. | 25 lines |
| `verify_repair(original, repaired, flagged_lines, language)` **(optional)** | Accepts a syntax repair only if it changed nothing but the flagged lines and now compiles. | 8 lines |

Suggested order: `check_syntax`, then `classify`, then `run_code`. Then, if you want, the optional `verify_repair` (without it, the tutor never trusts a syntax repair and gives syntax fixes only). Run the tests after each one:

```bash
pytest tests/week2/test_task1_sandbox.py -v -k check_syntax
pytest tests/week2/test_task1_sandbox.py -v -k classify
pytest tests/week2/test_task1_sandbox.py -v -k "python or cpp"
pytest tests/week2/test_task1_sandbox_optional.py -v      # optional: verify_repair
```

**Done when:** all 15 tests in `test_task1_sandbox.py` pass. (On Windows without WSL, the memory and output tests show as "skipped". That is fine. The C++ tests need g++ with sanitizers, so use WSL for those.)

## Step 4: Practice on three real-style doubts (about 30 minutes)

The folder `week2/tasks/task1_handson/` has three programs written like the doubts in the student SOPs. Run each one through your sandbox:

```bash
python scripts/run_code.py week2/tasks/task1_handson/program1_crash.py --input-file week2/tasks/task1_handson/program1_input.txt
python scripts/run_code.py week2/tasks/task1_handson/program2_slow.cpp --input-file week2/tasks/task1_handson/program2_input.txt
python scripts/run_code.py week2/tasks/task1_handson/program3_syntax.py --syntax-only
# optional, needs verify_repair:
python scripts/check_repair.py week2/tasks/task1_handson/program3_syntax.py week2/tasks/task1_handson/program3_repair_A.py --lines 7
python scripts/check_repair.py week2/tasks/task1_handson/program3_syntax.py week2/tasks/task1_handson/program3_repair_B.py --lines 7
python scripts/run_code.py week2/tasks/task1_handson/program3_repair_A.py --input-file week2/tasks/task1_handson/program3_input.txt
```

| Program | The student's doubt | Verdict you should get |
|---|---|---|
| 1 (Python) | "Next greater element crashes on my own test" | RE, IndexError on line 8 |
| 2 (C++) | "Stairs problem, Time Limit Exceeded for n = 45" | TLE after about 2 seconds |
| 3 (Python) | "Max sum of k numbers in a row, it won't even run" | CE, line 7: expected ':' |
| 3, repair A (optional) | Only the colon added | ACCEPTED. Runs with verdict OK but prints 0, the right answer is -3 |
| 3, repair B (optional) | Colon added and the logic quietly fixed | REJECTED: changed line 5 |

For each program, think about this (no need to write it down): what would you tell the student? What did the sandbox tell you, and what could it not tell you?

---

## Step 5: Report (about 15 minutes)

Write `reports/week2.md`, section "Task 1", **in your own words**. Do not paste AI-written text. Short is fine; it is about your experience, not about being right.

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
| Mandatory tests: all 15 in `test_task1_sandbox.py` pass gives 8 (marks are in proportion to tests passed; skipped tests on Windows do not count against you) | 8 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas, error messages and the docs. Write the graded code yourself. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| `g++: command not found` | Do Step 2. On macOS run `xcode-select --install`. |
| C++ tests fail with "cannot find -lasan" | Your g++ has no sanitizers (often MinGW on Windows). Use WSL. |
| TLE test takes forever | You forgot to pass the timeout, or you did not stop the process group on a timeout. `_run_with_limits` does this, so call it. |
| MLE test gets RE | Check `MemoryError` before the "anything else is RE" rule in `classify`. |
| Python CE test gets RE | `run_code` must call `check_syntax` first and return "CE" without running. |
| `verify_repair` rejects repair A | Pass the flagged lines as a list, for example `[7]`, and compare with `changed_lines`. |

## Looking ahead

Task 3 runs the student's program and a slow correct program on many random inputs through your `run_code`, and compares the outputs. That is how the tutor finds a wrong answer that the sandbox alone cannot see.
