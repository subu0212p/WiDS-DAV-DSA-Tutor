# Finding the Hidden Failing Test

Notes for [Task 3](../tasks/task3_stress_tester.md). Reading time: about 35 minutes, plus about 15 minutes for the links at the end.

**Watch first (short video):** [How to test your solution in Competitive Programming](https://www.youtube.com/watch?v=JXTVOyQpSGM) by Errichto. A strong competitive programmer builds a stress tester live: brute force, random generator, compare loop. This task automates exactly that.

*What to notice:* he writes the loop in bash on Linux; you don't need bash, because our `stress_test` in Python is that loop. Watch for these ideas. He writes the brute force from scratch and does not copy from the main solution, which is section 6 (trusting the brute force). He passes the seed to the generator, so a failure can be repeated. He compares outputs while ignoring extra spaces (`diff -w`), which is what `outputs_match` does. He makes the random inputs smaller by hand until the failing test is easy to read; our `shrink` does that for you. Near the end he says small tests will not catch overflow, which is why this task adds the big-values test. He also says sanitizers find crashes but slow the program, so time it with -O2 instead: that is Task 1 and Task 4. The video is about 16 minutes; the part about generating trees at the end is optional.

"It passes the samples but fails a hidden test" is the most common doubt in the student SOPs (20 of 55). The judge never shows the hidden test. This task builds the tool that finds one, usually in a few seconds, and makes it small enough to understand.

| Section | Topic |
|---|---|
| 1 | The idea in one picture |
| 2 | The three parts |
| 3 | Why small inputs |
| 4 | Shrinking |
| 5 | Big values |
| 6 | Trusting the brute force |
| 7 | LeetCode format |

---

## 1. The idea in one picture

```
                 ┌──────────────────────────┐
   generator ──► │  random small input      │
   (gen.py)      └──────────────────────────┘
                      │                │
                      ▼                ▼
             student's code      brute force
             (fast, maybe wrong) (slow, surely right)
                      │                │
                      ▼                ▼
                   output A         output B
                      └──── same? ─────┘
                       yes: next input
                       no:  FOUND IT -> shrink it -> show it
```

A real run, on `mentors-01` (Kadane's algorithm that never looks at the first number as the start of a longer subarray). It passes both samples of the problem, so the student only sees "wrong answer on a hidden test":

| Test | Size | Input array | Brute force says | Student says | |
|---|---|---|---|---|---|
| 1 | 1 | `[2]` | 2 | 2 | same |
| 2 | 1 | `[3]` | 3 | 3 | same |
| 3 | 1 | `[-9]` | -9 | -9 | same |
| ... | ... | ... | ... | ... | 38 more tests, all the same |
| 41 | 2 | `[-10, -8]` | -8 | -8 | same |
| 42 | 2 | `[2, 10]` | 12 | 10 | **different: found** |

Then shrinking turns `[2, 10]` into `[1, 1]`, and the tutor can say: *"Try your code on the array `1 1`. What should the answer be, and what does your code print?"*. That one line is enough evidence for the student to find the bug themselves.

`python scripts/stress.py --bug mentors-01` prints:

```
Found by random small inputs after 42 test(s), shrunk 4 time(s), size 2, 4.5 s

Input:
2
1 1
Expected output:
2
Your code printed:
1
```

---

## 2. The three parts

1. **The generator** (`problems/<id>/gen.py`, given). `generate(rng, n)` makes a random test case of size about n as a Python object (a list, a pair, a string). `format_input(case)` turns it into the text the program reads. `is_valid(case)` says if a case follows the problem's rules.
2. **The brute force** (`problems/<id>/brute.py`, given for our 15 problems). It is the slowest, most obvious way to solve the problem: try every subarray, every subset, every order. Slow does not matter, because the inputs are tiny. What matters is that it is surely right.
3. **The compare loop** (you write it: `stress_test`). Run both programs on the same input. Compare the outputs word by word (`"1 2\n"` and `"1  2"` are the same answer). A crash or a timeout of the student's code also counts as a failure.

`check_case` (given) runs one input through both programs. If the **brute force** fails, it raises `BruteForceError` instead of blaming the student: if our answer key is broken, we must not accuse anyone.

---

## 3. Why small inputs

Look at the 10 buggy mentor entries. Our tool finds 8 of them with random small inputs, and after shrinking each failing input has at most 4 numbers or characters. The other 2 are the C++ overflows of section 5.

Small inputs are good for three reasons:
- **Bugs live at the edges.** n = 1, all negative, two equal numbers. Small random inputs hit those cases very often.
- **They are fast.** Hundreds of tests run in a few seconds.
- **They are readable.** A student can trace `[-1]` by hand. Nobody traces 200 numbers.

So `stress_test` makes the sizes grow slowly: `n = 1 + t * max_n // n_tests`. The first third of the tests have size 1 to 3, and so on. The first failure found is therefore already small.

Two limits keep it quick for a student who is waiting: at most **300 tests or 20 seconds**, whichever comes first. If nothing is found, that is **evidence** the code is right, not proof. The tutor should say so honestly.

---

## 4. Shrinking

Sometimes the first failure is not tiny, for example `[-3, -7, -2, -9, -4, -1, -8, -5]`. **Shrinking** asks again and again: "is there a smaller version that still fails?"

The smaller versions to try (`shrink_candidates`, given), biggest cut first:
- drop the first half, drop the second half
- drop one element
- move one number toward 0 (to 0, to half, or one step)

Your `shrink` loop takes the **first** smaller version that still fails, and starts again from there. It stops when no smaller version fails. A real run on the bug above:

```
[-3, -7, -2, -9, -4, -1, -8, -5]
[-4, -1, -8, -5]        (dropped the first half: still fails)
[-8, -5]                (dropped the first half again)
[-5]                    (dropped the first half again)
[-2]                    (moved the number toward 0: -5 // 2 rounds to -2)
[-1]                    (one step toward 0; 0 itself would not fail)
```

Two rules make shrinking honest:
- A smaller version only counts if it **follows the problem's rules** (`gen.is_valid`). A student cannot be wrong on an input that can never happen.
- There is a limit on tries (`max_tries`), because every try runs two programs.

Shrinking is not magic. When parts of an input depend on each other (a range-sum query `l r` must stay inside the array), dropping an element often breaks the rules, so the result stays bigger. You will see this in the hands-on part with `mentors-02`.

---

## 5. Big values

**Short video for this section:** [Integer overflow](https://www.youtube.com/watch?v=JNu_9U4qq8E), a short demo in C.

*What to notice:* ignore the printf details and watch the numbers: 255 + 1 becomes 0, and 127 + 1 becomes -128. The same thing happens to a C++ `int` at about 2.1 billion (the video says "2 million", which is a slip). That is why our big-values test feeds the largest allowed numbers: small random tests never get that high. The usual fix is `long long`, or `1LL * a * b` when multiplying. When the sanitizer catches it, our tool shows one line like `main.cpp:11`.

Some bugs never show with small numbers. The classic one is **overflow in C++**: an `int` holds at most 2147483647, and three numbers of 10^9 add up to more. Small random numbers like 5 and -3 never get there.

So the tool has a second step, `big_values_test` (you write it). It uses `gen.generate_big`, which makes small inputs with the largest numbers the problem allows (10^9 and its neighbours). With the sanitizer from Task 1, the overflow becomes a clear runtime error with a line number:

```
Found by big values after 6 test(s) ...
Your code ended with RE:
main.cpp:11:29: runtime error: signed integer overflow: 1249999974 + 999999999 cannot be represented in type 'int'
```

That is `mentors-02` (prefix sums in `int`). Random small inputs miss it every time; big values find it in 6 tests.

Not every problem has `generate_big`. Sometimes big numbers make no sense (brackets, strings), and sometimes the **brute force cannot handle them**. The merge-intervals brute force marks every covered point, so intervals up to 10^9 would need billions of points. In that case `big_values_test` simply returns None.

---

## 6. Trusting the brute force

Everything above assumes the brute force is right. If it is wrong, the tutor tells a **correct** student that they have a bug. That is the worst thing a tutor can do.

For our 15 problems, the mentors checked every brute force against the correct solution on hundreds of inputs. But real students ask about LeetCode and CSES problems that are not in our pool. Then the tutor asks Ollama to write a brute force (`llm_write_brute`, given) and must decide whether to trust it.

A typical mistake a small model makes: asked for the maximum subarray sum, it writes

```python
n = int(input())
a = list(map(int, input().split()))
best = 0                                  # wrong start again!
for i in range(n):
    for j in range(i, n):
        best = max(best, sum(a[i:j + 1]))
print(best)
```

It looks obviously correct, and it is wrong on all-negative arrays, exactly the bug it should catch. If the tutor trusted it, it would call the correct student code wrong on `[-1]`.

So `accept_brute` (you write it) only accepts a brute force that gives the right output on **every sample test** of the problem. Here it works: the second sample of this problem is all negative, and `accept_brute` answers `(False, "sample 2: expected '-1', the brute force printed '0'")`. If it fails, the tutor asks the LLM once more, and if that also fails it gives up (`BruteForceError`) instead of guessing.

Passing the samples is a minimum, not a guarantee. A brute force can pass the samples and still be wrong on an edge case. Our tutor reduces the risk, but the reply should say "on this input your code prints X, I expected Y". It should never just say "you are wrong".

---

## 7. LeetCode format

Many SOPs use LeetCode, where you write a function inside `class Solution` and never read input yourself:

```python
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        ...
```

Our tools run stdin to stdout programs. So `wrap_leetcode` (given) adds a few lines around the class: they read each argument as one line of JSON (exactly like LeetCode's "custom testcase" box), call the method, and print the result as compact JSON:

```
input:   [-2,1,-3,4,-1,2,1,-5,4]
output:  6
```

`scripts/stress.py` and `scripts/run_code.py` do this for you when they see `class Solution`.

C++ LeetCode code needs a full `main` with input parsing for every type (vectors, trees, linked lists). That is too much for one week, so it is reading only: for C++ the student pastes a version with a `main`.

---

## Links

**Start here**
- freeCodeCamp, "How to build a stress tester": https://www.freecodecamp.org/news/build-a-stress-tester-debugging-tool/ (a short Python version of section 1: generator, brute force and compare loop)

**Core**
- "How Hypothesis works": https://hypothesis.works/articles/how-hypothesis-works/ (how a real testing library generates inputs and shrinks failures; read the parts on generating and shrinking)

**Optional**
- Neel Mishra, "Stress Testing: Generator, Brute Force and Comparator Scripts": https://neelmishra.github.io/blog/cp/contest-strategy/stress-testing.html (the competitive-programming way, in C++ with a small bash loop)
- A stress-testing script used by competitive programmers (bash, C++): https://github.com/bhupixb/Stress-Testing-bash-script
