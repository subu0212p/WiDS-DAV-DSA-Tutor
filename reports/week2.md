# Week 2 Report: Subodh Patel (subu0212p)

## Setup
- Laptop OS (and WSL or Colab?): macOS on an Apple Silicon MacBook Pro. `g++` is Apple clang 21. Python 3.12.10.
- Ollama model I used: none, I used `--no-model`.

## Task 1: Running code safely
1. What I tried first: I did `check_syntax`, then `classify`, then `run_code`, and ran the matching tests after each one. Then I ran the three practice programs: RE (IndexError on line 8), TLE after 2.02 s, and a syntax error on line 7.
2. What went wrong or confused me: 14 of 15 tests pass. `test_python_huge_list_gets_MLE` gives TLE instead of MLE on my Mac.
3. What I did about it (docs, a friend, AI): macOS can refuse the memory limit, so I wrapped that one `setrlimit` call in a `try/except`. The time and output limits still work. Without the memory limit, the huge list runs until the time limit stops it, so TLE is what I should expect here.
4. One thing I understand now: OK only means the program finished. It does not mean the answer is right.

## Task 2: The bug set
1. What I tried first: The two checks, `check_logic` and `check_correct` (12 of 12 tests pass). Then 4 entries: a bracket checker that crashes on an empty stack, merge intervals that breaks on a nested interval, Kadane in C++ with an `int` overflow, and a correct next-greater solution that goes from right to left. The validator says "All good" and the pull request is #25.
2. What went wrong or confused me: At first I was not sure which 4 program files I had to make. Also, my terminal cut off part of the display when I pasted `bug2.py`, so it was not clear that the whole file was saved.
3. What I did about it (docs, a friend, AI): The four programs are listed in point 1, each with a different bug type and one correct. The copy of `bug2.py` in the pull request was checked and is complete.
4. One thing I understand now: The set needs correct code too. Otherwise a tutor that always says "bug" would look perfect.

## Task 3: The stress tester
1. What I tried first: `stress_test`, then `shrink`, then the optional `big_values_test` (12 of 12 tests pass). On `mentors-04` (greedy coins) it found coins 7 and 3 with target 9 after 43 tests: the answer is 3 coins, the code prints -1.
2. What went wrong or confused me: On `mentors-02` the failing input was still size 18 after 27 shrink steps, and the run took 25.8 s. No small random input found this bug, only the big values did.
3. What I did about it (docs, a friend, AI): I kept the result as it is, because the input still shows the bug. I will study this part again before the mentors' test.
4. One thing I understand now: Small random numbers cannot overflow an `int`, so `mentors-02` was only found by the big values. Its input stays big because removing only a number or only a query can break the input rules.

## Task 4: The speed checker
1. What I tried first: `measure`, `loglog_slope` and `check_speed` (12 of 12 tests pass). Then two slow programs. `mentors-11` (two loops) took 0.443 s at n = 4096 and 1.700 s at n = 8192, and did not finish at 16384. Its slope is 1.89, so O(n^2). `mentors-13` (recursion with no memo) took 0.027 s at n = 64 and did not finish at n = 128.
2. What went wrong or confused me: `mentors-13` has no slope at all, but the tool still says "too slow". Every run that finished was under 0.1 s, too short to use for a slope, and the next size did not finish.
3. What I did about it (docs, a friend, AI): The tool's own output explains it: the jump from n = 64 to n = 128 is too big for any small power of n.
4. One thing I understand now: When n doubles and the time goes up about 4 times, the code is O(n^2). A jump from almost instant to never finishing means exponential growth, even without a slope.

## Task 5: The tutor's brain
1. What I tried first: `parse_action`, `run_agent` and `compose_reply` (17 of 17 tests pass). Then I ran the tutor on two doubts with `--no-model`, so it used the fixed fallback plan. On `mentors-01` it ran the samples and the stress test, and showed that the input `1 1` should give 2 but the code prints 1. On `mentors-14`, which is correct code, it ran all three checks and said it could not find a problem.
2. What went wrong or confused me: Without a model, the guiding question is a general template ("Trace your code by hand on this input..."), so it does not say anything specific about the bug. Nothing failed: the tests I ran all passed.
3. What I did about it (docs, a friend, AI): Nothing needed fixing. `run_agent` is the longest function this week, so I will study it again before the mentors' test.
4. One thing I understand now: The tutor can only say "bug" if a tool showed the code failing. When it finds nothing, it says "That is evidence, not proof" instead of inventing a bug.

## Task 6: Measuring the tutor
1. What I tried first: `verify_failing_input`, `score_entry` and `summarize` (15 of 15 tests pass), then the tools-only run on all 19 entries. It found 13 of 16 bugs (81%), with 0 of 3 false alarms, 0 bugs claimed without proof and 0 of 19 replies that leaked the answer. It took 10.1 seconds per doubt on average.
2. What went wrong or confused me: It missed three entries. `mentors-09` and `mentors-10` do not compile, and without a model nobody repairs the syntax, so their logic is never tested. `mentors-12` is a slow C++ program that was missed on my laptop. The likely reason is that the time was too close to the limit for a clear "too slow", but I have not confirmed that.
3. What I did about it (docs, a friend, AI): The two syntax misses are expected in tools mode. To check `mentors-12`, I would run the speed checker on it alone and look at the verdict.
4. One thing I understand now: Detection and false alarms have to be read together. A tutor that always says "bug" would find everything, but it would also be wrong on every correct program.
