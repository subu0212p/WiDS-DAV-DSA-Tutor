# Week 2: Give the Tutor Hands

Last week the tutor learned to **look things up** before answering. This week it learns to **check things by running them**, in Python and in C++.

## The idea in one picture

Think of two teaching assistants.

- The first one glances at your code and says *"hmm, check your edge cases."* Maybe right, maybe wrong, and not much help either way.
- The second one **runs your code** next to a slow but surely correct version on hundreds of tiny random inputs, and comes back with: *"On the input `1 1` your code prints 1, the answer is 2. Trace your loop by hand on it: which numbers does it look at?"*

The second one is the tutor we build this week. Its most important rule:

> **The tutor never says "your code is wrong" unless it has run the code and seen it fail.** And it never hands over the corrected code: it gives the evidence and one question, so the student finds the bug.

```
 Student: "My Kadane passes both samples but fails a hidden test." + code
                                   │
                  ┌────────────────▼─────────────────┐
                  │ Syntax gate: does it compile?    │  Task 1
                  │ if not: repair ONLY broken lines │
                  └────────────────┬─────────────────┘
                  ┌────────────────▼─────────────────┐
                  │ Agent (Ollama): which tool next? │  Task 5
                  └───┬────────────┬────────────┬────┘
           ┌──────────▼───┐ ┌──────▼───────┐ ┌──▼─────────────┐
           │ run samples  │ │ stress test  │ │ speed check    │
           │ in a sandbox │ │ + shrinking  │ │ is it fast     │
           │ (Task 1)     │ │ + big values │ │ enough? (T. 4) │
           └──────────────┘ │ (Task 3)     │ └────────────────┘
                            └──────────────┘
                  ┌────────────────▼─────────────────┐
                  │ Notes search with the evidence   │  Week 1 + Task 5
                  └────────────────┬─────────────────┘
                                   ▼
   Reply, logic first:  What I found: on "1 1" your code prints 1, expected 2.
                        A question to think about: ...
                        Syntax fixes (if any) ... To read: ...

 Measured on the whole class bug set (Task 2) by the scorer (Task 6).
```

A longer walk through the whole week, from your first command to your last table, is in **[the student guide](student_journey.md)**.

## By the end of this week you can explain, in your own words

1. Why running a stranger's code is dangerous, and how **time, memory and output limits** protect you; what each **verdict** means (OK, CE, RE, TLE, MLE, OLE); and why C++ gets **sanitizers** (Task 1)
2. What makes a **realistic bug**, and why a test set must contain correct code too (Task 2)
3. How **stress testing** finds the hidden test, why the **smallest** failing input matters, and how **big values** catch C++ overflow (Task 3)
4. How to read a problem's limits as a speed target, and how timings at doubling sizes show the **growth** (Task 4)
5. What an **agent** is, why our model only **chooses tools** and never states facts, and why the reply puts **logic first** (Task 5)
6. How to **measure** a tutor honestly: the four boxes, detection and false alarms, "k of n", fair comparisons (Task 6)

New words are in the **[glossary](../glossary.md#week-2)**.

## What this week is NOT

- Not the hint ladder (several hints from vague to specific) or a strong leak guard. That is Week 3.
- Not a web app. That is Week 4.
- Not an agent framework (LangChain, CrewAI, ...). You write the loop yourself; it is about 35 lines.
- Not fine-tuning. A small local model is enough because the tools carry the facts.
- Not perfect security. Our sandbox is a strong speed bump, not a wall. Docker is reading only this week.

## Watch first (short videos, one per new idea)

| Task | Video | What it shows |
|---|---|---|
| 1 | [System Design: Online Judge for coding contests](https://www.youtube.com/watch?v=eg0nlYcbLpo) (Gaurav Sen) | what a judge does with your code, and why it runs it in a box |
| 2 | [Mutation Testing](https://www.youtube.com/watch?v=KdweKeg40JI) (TU Delft) | planting realistic bugs on purpose |
| 3 | [How to test your solution in Competitive Programming](https://www.youtube.com/watch?v=JXTVOyQpSGM) (Errichto) | a stress tester built live |
| 3 | [Integer overflow](https://www.youtube.com/watch?v=JNu_9U4qq8E) | why big values break an `int` (for the big-values test) |
| 4 | [Learn Big O notation](https://www.youtube.com/watch?v=XMUe3zFhM5c) (Bro Code) | how code slows as data grows: O(1) to O(n²) |
| 5 | [What are AI Agents?](https://www.youtube.com/watch?v=F8NKVhkZZWI) (IBM Technology) | a model that reasons and calls tools |
| 6 | [The Confusion Matrix](https://www.youtube.com/watch?v=Kdsp6soqA7o) (StatQuest) | the four boxes of Task 6 |
| Midterm | [What is RAG?](https://www.youtube.com/watch?v=T-D1OfcDW1M) (IBM Technology) | a reminder of Week 1 |

Each notes page has a short "What to notice" line under its video, which links the video to our own code and words.

## Before you start (Day 8, about 30 minutes)

Follow the **"Week 2" part of the [setup guide](../setup/setup_guide.md)**: install g++ and check the sanitizers, then install Ollama and pull the model that suits your laptop's RAM. No model on your laptop? Every task has a "no model" way with no mark loss.

Setup tips from Week 1's feedback:
- macOS ships an old Python (3.9). Install 3.12 and check with `python3 --version`.
- Don't keep the repo inside OneDrive or another synced folder: git and the corpus download time out there.
- If a Groq model name gives a 404, the name changed: copy a current one from the provider's model list. Reasoning models need a bigger `max_tokens` (2000 or more).

## Suggested pace (Days 8 to 16, about 2 hours a day)

The pace below is for the **mandatory** parts. Every task also has optional parts (no marks) for when you have time: see the table under "The tasks".

| Day | Read and watch | Build |
|---|---|---|
| **Day 8** | Setup; [Running code safely](resources/running_code_safely.md) | [Task 1: the sandbox](tasks/task1_sandbox.md) |
| **Day 9** | [Making a good bug set](resources/making_a_good_bug_set.md) | [Task 2: your bug set](tasks/task2_bug_set.md): checker and 4 entries |
| **Day 10** | [Stress testing](resources/stress_testing.md) | Open your Task 2 pull request (**by the end of Day 10**, so the class set can be merged); start [Task 3](tasks/task3_stress_tester.md) |
| **Day 11** | [Is it fast enough?](resources/is_it_fast_enough.md) | Finish Task 3; [Task 4: the speed checker](tasks/task4_speed.md) |
| **Day 12** | [Building the tutor's brain](resources/building_the_tutors_brain.md) | [Task 5: the agent](tasks/task5_agent.md) |
| **Day 13** | [Measuring the tutor honestly](resources/measuring_the_tutor.md) | [Task 6: measuring](tasks/task6_measuring.md): code and the tools run. **Midterm released in the evening.** |
| **Day 14** | – | **Light day.** Catch up, or try an optional part; mentor check-in. **Hidden doubts released.** |
| **Day 15** | [Midterm guide](../midterm/README.md) | Midterm Part 1 (Part 2 is optional) |
| **Day 16** | – | Midterm Parts 3 and 4, then fill in the response form. **Due at the end of the day.** |

## The tasks

| Task | Mandatory (graded) | Optional (no marks) | Marks |
|---|---|---|---|
| [1. The sandbox](tasks/task1_sandbox.md) | `check_syntax`, `classify`, `run_code`: run Python and C++ safely, with verdicts | `verify_repair`: check a syntax repair | 10 |
| [2. Your bug set](tasks/task2_bug_set.md) | `check_logic`, `check_correct`; 4 entries (3 logic, 1 correct), pull request | `check_syntax_and_logic`, `check_slow`; 1 entry of each | 10 |
| [3. The stress tester](tasks/task3_stress_tester.md) | `stress_test`, `shrink`: find, shrink and show a failing input | `big_values_test`, `accept_brute` | 10 |
| [4. The speed checker](tasks/task4_speed.md) | `measure`, `loglog_slope`, `check_speed`: time at growing sizes, name the growth, give a verdict | `predict_seconds` | 10 |
| [5. The tutor's brain](tasks/task5_agent.md) | `parse_action`, `run_agent`, `compose_reply`: the agent loop, the evidence rule, the reply | `evidence_query`, `question_is_safe` | 10 |
| [6. Measuring the tutor](tasks/task6_measuring.md) | `verify_failing_input`, `score_entry`, `summarize`; the tools-only table | `by_doubt_type`, `compare`; agent and plain-model runs | 10 |
| [Midterm](../midterm/README.md) | Part 1 one tutor, Part 3 hidden doubts, Part 4 report | Part 2 one measured improvement | 40 |

Every optional function already has a one-line stand-in, so your tutor still runs end to end without it. Its tests are in the `_optional` test files.

Each task: **8 marks for its mandatory tests** (the test file without `_optional` in its name, in proportion to tests passed) and **2 for its report section**. The report is short and about your experience: what you tried, what went wrong, what you did about it, one thing you understand now. Type it yourself, in your own words.

**Help policy:** AI may help you understand ideas and error messages. Write the graded code yourself. Type the reports yourself.

## Done when

- [ ] the mandatory tests pass: `pytest tests/week2 -v --ignore-glob="*_optional.py"` (or you know exactly which tests fail and why)
- [ ] `python scripts/run_code.py week2/tasks/task1_handson/program2_slow.cpp` gives a verdict, with sanitizers
- [ ] your 4 entries pass `python benchmark/validate_code_sets.py benchmark/bug_set/yourname.jsonl`, and your pull request is open
- [ ] `python scripts/stress.py --bug mentors-01` prints a failing input found by **your** stress tester
- [ ] `python scripts/speed.py --bug mentors-11` says "too slow", with your measurements
- [ ] `python scripts/agent.py --bug mentors-01` (or with `--no-model`) gives an evidence-based reply from **your** agent
- [ ] your three Task 6 tables are in `reports/tables/`
- [ ] `reports/week2.md` has a section for every task, typed by you

## How to submit

Everything goes into **your own fork** of the course repo, the same fork you used in Week 1. There is no separate answer sheet: you write your code **inside the given files**, in place of the `raise NotImplementedError(...)` lines, and the tests check it. Mentors grade by cloning your fork and running `pytest`.

**1. Get Week 2 into your fork (once, on Day 8).** **Do not clone or fork again**: that would start you from an empty Week 1. Keep your fork and your Week 1 folder, and bring in only the new part:

1. On **your fork's** GitHub page, press **Sync fork**, then **Update branch**.
2. In your Week 1 repo folder on your laptop, run `git pull`.

Week 2 does not change any file you wrote in Week 1, so your work stays as it is.

> **If GitHub shows a red "Discard N commits" button, do NOT press it.** It deletes your Week 1 work from your fork. It only appears if you edited one of the course's guide files (like `README.md`). Do this on your laptop instead:
> ```bash
> git pull --no-rebase https://github.com/ummehani113/WiDS-DAV-DSA-Tutor.git main
> ```
> If git says a file has a conflict, keep the course's version of that file: `git checkout --theirs <file>`, then `git add <file>`, `git commit -m "Merge Week 2"` and `git push`. Stuck? Ask a mentor before pressing anything.

New to the course and never did Week 1? Fork the course repo now: you get Week 1 and Week 2 together.

**2. Start your report (once).** Copy `week2/report_template.md` to `reports/week2.md` and fill in each task's section as you finish it.

**3. What your fork must have at the end of Week 2:**

```
tutor/tools/sandbox.py                      Task 1: your 3 functions (+1 optional)
benchmark/validate_code_sets.py             Task 2: your checker
benchmark/bug_set/<your-github-name>.jsonl  Task 2: your 4 entries, up to 6 (also sent as a pull request)
tutor/tools/stress.py                       Task 3: your functions
tutor/tools/complexity.py                   Task 4: your functions
tutor/agent.py                              Task 5: your 3 functions (+2 optional)
tutor/eval/bug_metrics.py                   Task 6: your functions
reports/tables/bug_eval_tools.md            Task 6 table (the script saves it here)
reports/tables/bug_eval_agent.md            optional
reports/tables/bug_eval_compare.md          optional
reports/week2.md                            your report: Task 1 to Task 6, 4 short answers each
```

The midterm adds `tutor/main.py`, `reports/midterm.md` and its tables in `reports/tables/` (see the [midterm guide](../midterm/README.md)).

**4. Rules, so the tests can grade you:**
- Do not rename or move files or functions, and do not edit anything in `tests/`.
- Push task by task if you can: after each task run `git add -A`, `git commit -m "Task 1"`, `git push`. This is the better way, because mentors can see your progress and help early. Pushing the whole week at once before the deadline is also accepted.
- Tables go in `reports/tables/`. The `outputs/` folder is never uploaded to GitHub (`.gitignore` skips it), so don't put anything you want graded there.
- Never push your `.env` file.

**5. Fill in the Week 2 response form** with your fork's link (the same form as Week 1). The midterm has its own required column: paste the link to `reports/midterm.md` in your fork.

## Mentor check-in (10 minutes, Day 14)

Your mentor will ask a few of these. There are no trick questions; they want to hear your own words.

1. Show me one failing input your stress tester found. Why is the smallest one the most useful?
2. Why does the C++ overflow in `mentors-02` not show up on small random inputs? What finds it?
3. Your speed checker says "not sure" sometimes. Why is that an honest answer?
4. In your agent, what stops the model from inventing a bug?
5. **When should the tutor not trust one of its own tools?** (For example: a brute force written by the model, a timing on a busy laptop, a stress test that found nothing.)
6. Which of your bug-set entries was the hardest to make realistic, and why?
7. In your Task 6 table, show me one miss. What would you change to catch it?

## Common problems

| Problem | What to do |
|---|---|
| C++ tests are skipped | g++ is not found. See the setup guide; on Windows use WSL. |
| "cannot find -lasan" | Your g++ has no sanitizers (MinGW on Windows). Use WSL. |
| Memory and output tests are skipped on Windows | Expected without WSL: those limits need Linux or macOS. |
| Ollama is slow or the laptop freezes | Use a smaller model from the setup guide, or `--no-model`. |
| `ConnectionError` from the model | Is Ollama running? Is `LLM_BASE_URL=http://localhost:11434/v1` in `.env`? Did you `ollama pull` the model? |
| `ModuleNotFoundError: tutor` | Run commands from the repo's top folder, not from inside `scripts/`. |
| A test passes on your laptop but not on a friend's | Timing tests have wide margins, but a very busy laptop can still fail one. Close heavy programs and rerun only that test. |

## Looking ahead

Week 3 makes the tutor a better teacher: a router for the 7 doubt types, a hint ladder that starts vague and gets specific, a stronger leak guard, and better search. Every change is measured with the Task 6 tables you make this week.
