# Running Code Safely

Notes for [Task 1](../tasks/task1_sandbox.md). Reading time: about 40 minutes, plus about 20 minutes for the links at the end.

**Watch first (short video):** [System Design: Online Judge for coding contests](https://www.youtube.com/watch?v=eg0nlYcbLpo) by Gaurav Sen (GKCS). It shows what a judge does with the code you submit, and why it runs that code inside a box.

*What to notice:* two ideas. First, the judge runs your code on an input and compares its output with the known answer. Second, it runs code it does not trust inside a box, so a bad program, like one that runs `rm -rf`, cannot hurt the server. He never says the word "sandbox", but that box is exactly what a sandbox is: any closed space that limits what a program can touch. A virtual machine (a whole pretend computer) and a container (a lighter box that shares the real computer's core) are two heavy kinds of sandbox. Ours is lighter still: an ordinary process in its own temporary folder, with limits. The middle part about message queues and S3 is about handling thousands of users at once; you can skip it. The video does not talk about limits. Our box adds a time limit, a memory limit and an output limit, and then gives one verdict: OK, CE, RE, TLE, MLE or OLE.

In Week 1 the tutor only read text: the student's question and the CP-Algorithms notes. In Week 2 the tutor starts to **run the student's code**, because most doubts ("fails a hidden test", "too slow", "it crashes") can only be answered by running it. This page explains how to do that without risking your laptop, and how to describe exactly what happened.

| Section | Topic |
|---|---|
| 1 | Why the student's code never runs inside the tutor |
| 2 | Verdicts: the ways a run can end |
| 3 | "OK" does not mean "correct" |
| 4 | Syntax problems and logic problems are different |
| 5 | C++ in 10 minutes: compiling, sanitizers, debug mode |
| 6 | Limits in Python: time, memory, output |
| 7 | What we are not doing (Docker, isolate) |
| 8 | How online judges do the same thing |

---

## 1. Why the student's code never runs inside the tutor

The easy way to run code is `exec(code)` inside the tutor's own Python. Here are three things that go wrong:

1. **The endless loop.** The student forgot `i += 1`. `exec` never returns, so the tutor freezes.
2. **The memory eater.** `a = [0] * 10**10` asks for 80 GB. Your laptop starts swapping, then the operating system kills a random program, maybe your editor.
3. **The accident.** The student's code has `open("data.txt", "w")` left over from a homework template. It overwrites a file in the tutor's folder.

None of these students meant any harm. They are normal bugs. So the rule is:

> The student's code always runs as a **separate program** (a separate process), in a **fresh temporary folder**, with **limits** on time, memory and output. The tutor only sees the text it printed and how it ended.

```
   input text (stdin)                               output text (stdout)
   "4\n3 1 2 5\n"  --->  [ student's program ]  --->  "5 2 5 -1\n"
                          separate process               + error text (stderr)
                          temp folder, limits            + how it ended (verdict)
```

Python starts a separate program with the `subprocess` module:

```python
import subprocess, sys
p = subprocess.run([sys.executable, "main.py"], input="2 3\n",
                   capture_output=True, text=True, timeout=2)
print(p.returncode, p.stdout, p.stderr)
```

- `sys.executable` is the Python that is running the tutor, so the student's code uses the same version.
- `timeout=2` stops the program after 2 seconds.
- `returncode` is the exit code. `0` means it finished normally. On Linux and macOS, a negative number `-S` means it was stopped by signal `S` (for example `-9` is SIGKILL).

Every Week 2 tool (stress tester, complexity checker, agent) runs code through the one function you write in Task 1: `run_code`. That is why it has to be reliable.

---

## 2. Verdicts: the ways a run can end

A **verdict** is one word that says how the run ended. We use the same words as online judges.

| Verdict | Meaning | Typical cause | How we detect it |
|---|---|---|---|
| OK | Finished normally (exit code 0) | Nothing crashed | `returncode == 0` |
| CE | Compile error: it never started | Missing `:` or `;`, a typo in a name (C++) | `check_syntax` finds a problem, or g++ fails |
| RE | Runtime error: crashed while running | Index out of range, division by zero, overflow caught by the sanitizer | Non-zero exit code with no other clue |
| TLE | Time limit exceeded | Endless loop, or a slow algorithm (O(n²) when n = 10^5) | We stopped it at the time limit |
| MLE | Memory limit exceeded | Huge list, recursion that keeps allocating | `MemoryError` in stderr, or killed by SIGKILL |
| OLE | Output limit exceeded | Printing inside an endless loop | "File too large" in stderr, or killed by SIGXFSZ |

Judges have one more verdict, "Wrong answer". The sandbox can never say that, because it does not know the right answer. That is the next section.

The order of the checks matters. A program that hit the time limit also has a strange exit code, so check TLE first, then OK, then the memory and output clues, and call everything else RE. The docstring of `classify` in `tutor/tools/sandbox.py` lists the exact order.

---

## 3. "OK" does not mean "correct"

This is the most important idea of the week. Here is a program from the practice folder (`tasks/task1_handson/program3_repair_A.py`). It is meant to print the biggest sum of `k` numbers in a row:

```python
n, k = map(int, input().split())
a = list(map(int, input().split()))
best = 0
window = sum(a[:k])
for i in range(k, n):
    window += a[i] - a[i - k]
    best = max(best, window)
print(best)
```

We ran it through `run_code` with the input `5 2` and `-3 -1 -2 -5 -4`:

```
verdict: OK    stdout: "0"    seconds: 0.03
```

The verdict is OK, but the answer is wrong. The right answer is -3 (the window `-1 -2`). `best` starts at 0, and when every number is negative no window ever beats 0. It also never compares the first window.

So the sandbox only answers "did it finish, and what did it print?". Deciding whether the printed answer is right needs a second program to compare with. That is Task 3: the stress tester compares with a slow but correct brute force.

---

## 4. Syntax problems and logic problems are different

Many students send code that does not compile **and** has a logic bug. Our tutor treats these two separately:

- A **syntax problem** (missing colon, missing semicolon, a typo) teaches nothing. The student is simply told: "line 7 needs a `:` at the end".
- A **logic problem** (wrong starting value, wrong loop bound) is where the learning is. The tutor does not hand out the fix. It gives evidence and a guiding question.

The tutor still needs the code to **run** before it can find the logic problem. So it does this:

```
 1. Syntax gate      check_syntax(code)  ->  "line 7: expected ':'"
 2. Scratch repair   make a private COPY with only line 7 fixed
                     (in Task 5 the LLM proposes this copy)
 3. Diff check       verify_repair(original, copy, flagged_lines=[7])
                       - did the copy change ONLY the flagged lines?
                       - does the copy compile now?
 4. Logic tests      run the copy (Tasks 3 and 4) to find the logic bug
 5. Reply            logic problem first (evidence and a question, no corrected code),
                     then the syntax fix, said directly
```

Why is step 3 so strict? The practice folder has the broken program (`program3_syntax.py`) and two repairs of it. Both fix the missing colon on line 7.

| Repair | What changed | verify_repair says |
|---|---|---|
| A | Only line 7 (added `:`) | `(True, "ok")` |
| B | Line 7, **and** it moved `best = window` below the window sum, which fixes the logic bug | `(False, "changed line 5, which was not flagged")` |

Repair B looks helpful. But if the tutor tested repair B it would tell the student "your logic is fine", which is false for the code the student actually wrote. An LLM asked to fix a syntax error quite often "helpfully" fixes more, so we check its work with code instead of trusting it.

To find which lines changed, Python's `difflib` compares two lists of lines. The helper `changed_lines` does this and is given to you.

---

## 5. C++ in 10 minutes: compiling, sanitizers, debug mode

About a sixth of the student SOPs are in C++, so the tutor runs C++ too. C++ has two steps: **compile** (turn the source into a program file) and **run**.

```
g++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -D_GLIBCXX_DEBUG main.cpp -o main
./main < input.txt
```

The compile step is given to you (`compile_cpp`). Here is what the flags do:

| Flag | What it does | Why we want it |
|---|---|---|
| `-std=c++17` | Use the C++17 version of the language | Same as most judges |
| `-O1 -g` | Light optimisation, keep line numbers | Error messages point at the right line |
| `-fsanitize=address` | Checks every memory access | Reading past the end of an array becomes a clear error, not silent garbage |
| `-fsanitize=undefined` | Checks integer overflow, division by zero and similar | `int` overflow becomes an error with a line number |
| `-fno-sanitize-recover=all` | Stop at the first problem | Otherwise some checks only print a warning and keep going |
| `-D_GLIBCXX_DEBUG` | Debug version of `vector`, `map` and the rest | `v[10]` on a vector of size 5 is reported |

Why this matters: in plain C++, many bugs do **not** crash. Reading `v[10]` may just return a random number, and the student gets a wrong answer with no clue why. With these flags, the same bug gives verdict RE and a message like this one (from our tests):

```
main.cpp:4:22: runtime error: signed integer overflow: 1 + 2147483647 cannot be represented in type 'int'
```

That line number is exactly the evidence the tutor needs.

One catch: the address sanitizer reserves a huge amount of memory address space when the program starts (it does not really use it). So we do **not** set a memory limit for C++ programs. The time limit and output limit still apply.

The syntax check for C++ is `g++ -std=c++17 -fsyntax-only`. It only checks that the code would compile, which is much faster than a full compile.

Windows users: the MinGW version of g++ does not include sanitizers. Use WSL (see the setup guide, section "Week 2: C++ and Windows").

---

## 6. Limits in Python: time, memory, output

On Linux and macOS, the operating system can put limits on a program before it starts. Python reaches these through the `resource` module. We set them in `preexec_fn`, a function that runs in the new process just before the student's code starts.

| Limit | `resource` name | What happens when it is hit |
|---|---|---|
| Memory | `RLIMIT_AS` | Python raises `MemoryError` |
| Output file size | `RLIMIT_FSIZE` | Writing more gives "File too large" (or signal SIGXFSZ) |
| CPU time | `RLIMIT_CPU` | Signal SIGXCPU, a backup for the normal timeout |

The output limit only works on files, so stdout goes to a file in the temp folder instead of a pipe, and we read the file back afterwards.

Two more pieces are given to you:

- **Process group.** `start_new_session=True` puts the program and anything it starts into its own group, so on a timeout we stop the whole group (`os.killpg`), not just the parent.
- **Guard.** For Python programs, a small launcher (`GUARD`) runs the student's file and blocks a few dangerous actions with an audit hook: deleting files, opening network connections, starting other programs. This is a speed bump against accidents, not a wall. Section 7 explains why.

Windows has no `resource` module and no signals like SIGXFSZ. On Windows without WSL, the memory and output tests are skipped, not failed.

---

## 7. What we are not doing (Docker, isolate)

Our sandbox stops **accidents**: endless loops, huge memory, too much output, writing files. It does not stop someone who is **trying** to break out. A determined person can get around the Python audit hook, and C++ code has no guard at all.

Systems that run code from strangers use stronger walls:

- **Docker** runs the program inside a container with its own file system and no network.
- **isolate** (used by the IOI and many judges) uses Linux kernel features to lock the program in.

For this course we only read about them (links below). Our tutor runs on your own laptop, on code from students in the course, so protection against accidents is enough. If you ever put the tutor on a public website, you would need one of these.

---

## 8. How online judges do the same thing

LeetCode, Kattis and our tutor all do the same three steps: compile, run with limits, report a verdict. The names differ a little.

| What happened | LeetCode | Kattis | Our tutor |
|---|---|---|---|
| Does not compile | Compile Error | Compile Error | CE |
| Crashed | Runtime Error | Run Time Error | RE |
| Too slow | Time Limit Exceeded | Time Limit Exceeded | TLE |
| Too much memory | Memory Limit Exceeded | Memory Limit Exceeded | MLE |
| Too much output | Output Limit Exceeded | Output Limit Exceeded | OLE |
| Finished, answer wrong | Wrong Answer | Wrong Answer | sandbox cannot tell (Task 3 can) |
| Finished, answer right | Accepted | Accepted | OK, then checked by Task 3 |

Codeforces uses the same names (Accepted, Wrong answer, Time limit exceeded and so on).

The big difference: a judge has the hidden tests and their correct answers, so it can say "Wrong answer on test 7". It never tells the student **why**. Our tutor does not have the hidden tests, so it has to make its own (Task 3) and then explain the why. That is the point of Week 2.

---

## Links

**Start here**
- Python docs, `subprocess.run`: https://docs.python.org/3/library/subprocess.html#subprocess.run (the first example, and the `input` and `timeout` arguments)
- Kattis, list of possible judgements (one line per verdict): https://support.kattis.com/support/solutions/articles/79000141261-list-of-possible-judgements

**Core**
- Python docs, `resource` module: https://docs.python.org/3/library/resource.html (only `setrlimit` and the `RLIMIT_*` names)
- Python docs, `difflib.SequenceMatcher`: https://docs.python.org/3/library/difflib.html#sequencematcher-objects
- GCC docs, instrumentation options (search the page for "fsanitize=address"): https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html

**Optional**
- AddressSanitizer explained by its authors: https://github.com/google/sanitizers/wiki/AddressSanitizer
- Python audit hooks (PEP 578): https://peps.python.org/pep-0578/
- isolate, the sandbox used by the IOI: https://github.com/ioi/isolate
- Docker, get started: https://docs.docker.com/get-started/
