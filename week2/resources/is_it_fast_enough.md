# Is It Fast Enough?

Notes for [Task 4](../tasks/task4_speed.md). Reading time: about 35 minutes, plus a 10-minute timing exercise and about 10 minutes for the links.

**Watch first (short video):** [Learn Big O notation](https://www.youtube.com/watch?v=XMUe3zFhM5c) by Bro Code. "How code slows as data grows", with a graph of O(1), O(log n), O(n), O(n log n) and O(n²).

*What to notice:* three things. Big-O counts steps, not seconds; small parts are dropped (n + 1 is just n); and the 1,000 vs 1,000,000 example shows why O(n²) becomes too slow when n is large. Our speed check uses the same names (O(n), O(n log n), O(n²)), but it gets them by timing real code at growing sizes, which the video doesn't show. Section 4 redraws the video's graph with both axes on a log scale, where each curve becomes a straight line and its slope gives the power. One correction: O(log n) time still grows as n grows, just very slowly (the video says "increasingly less time").

| Section | Topic |
|---|---|
| 0 | Exercise: time three programs yourself (do this first) |
| 1 | Why the stress tester is blind here |
| 2 | Reading the limits as a speed target |
| 3 | Timing at growing sizes |
| 4 | The log-log slope |
| 5 | Noise |
| 6 | Exponential recursion |
| 7 | The prediction and the verdict |
| Appendix | Fitting every curve (reading only) |

---

## 0. Exercise: time three programs yourself (do this first)

Before reading on, time the three tiny programs in `week2/tasks/task4_handson/`. Each line doubles n:

```bash
python scripts/time_it.py week2/tasks/task4_handson/one_loop.py 250000 500000 1000000 2000000
python scripts/time_it.py week2/tasks/task4_handson/sort_it.py 250000 500000 1000000 2000000
python scripts/time_it.py week2/tasks/task4_handson/two_loops.py 1000 2000 4000
```

Fill in this table: divide each time by the time just above it.

| Program | Times you got | Ratios when n doubles |
|---|---|---|
| one loop | | |
| sort | | |
| two loops | | |

Here is what we got on a laptop, so you can compare:

| Program | n | seconds | ratio |
|---|---|---|---|
| one loop | 250 000 / 500 000 / 1 000 000 / 2 000 000 | 0.069 / 0.121 / 0.216 / 0.348 | ×1.75, ×1.79, ×1.61 |
| sort | same | 0.089 / 0.133 / 0.240 / 0.460 | ×1.49, ×1.80, ×1.92 |
| two loops | 1 000 / 2 000 / 4 000 | 0.069 / 0.186 / 0.758 | ×2.7, ×4.1 |

Two things to notice. Two loops goes ×4 when n doubles, and one loop goes about ×2. And one loop is **not** exactly ×2: the first ratio is pulled down because about 0.03 s of every run is just Python starting up, whatever n is. Section 5 comes back to this.

---

## 1. Why the stress tester is blind here

`mentors-11` solves maximum subarray sum with two loops: try every start, add numbers one by one. Its answers are always right, so the Task 3 stress tester finds nothing. But the judge says **Time Limit Exceeded**, because n can be 200 000.

Slow code is a different kind of doubt: "my answer is right, why is it rejected?". To answer it, the tutor has to **time** the code, not just compare outputs. 7 of the 55 SOP doubts are this kind, and so are the "my recursion hangs" ones.

---

## 2. Reading the limits as a speed target

Every problem gives limits, like `1 <= n <= 2*10^5`, and a time limit, usually 1 or 2 seconds. Together they tell you how fast the solution must be. A judge's computer does roughly **10^8 simple steps per second in C++**. So:

| Biggest n | What fits in about a second (C++) |
|---|---|
| up to 20 | exponential, like O(2^n) (try every subset) |
| up to 400 | O(n³) |
| up to 7 500 | O(n²) |
| up to 5×10^5 | O(n log n) |
| up to 5×10^6 | O(n) |

(From the USACO Guide, linked below.) Python is roughly 10 to 50 times slower than C++, so in Python the targets are tighter: O(n²) is usually too slow already at n = 10^4.

Our problems store this as `max_n`, `time_limit` and `growth` in `problem.json`. For example, maximum subarray sum has `max_n = 200000`, a 2-second limit, and needs "O(n) or O(n log n)".

---

## 3. Timing at growing sizes

The tool runs the program on random inputs of size 8, 16, 32, ... doubling each time, up to `max_n`. It writes down the time for each size and stops early as soon as one size takes too long. A real run on `mentors-11`:

```
        n    seconds (fastest of 3)
        8    0.030
      ...      ...      (all about 0.03: just Python starting up)
      512    0.039
     1024    0.072
     2048    0.177
     4096    0.751
     8192    did not finish in 4 s
```

Read it like the exercise: from 2048 to 4096 the time went ×4.2, so two loops, O(n²). At 8192 it didn't finish in 4 seconds, and the biggest input is 200 000, 24 times bigger again. That is already enough to say **too slow**.

Why stop early? At n = 200 000 this program would need about half an hour (0.75 s × (200 000 / 4 096)², about 1 800 s). Nobody waits that long for a tutor.

---

## 4. The log-log slope

Ratios are easy to read but jumpy. The **log-log slope** turns the whole trend into one number.

If time = c × n^k, then taking logs of both sides gives log(time) = log(c) + k × log(n). That is a straight line, and its slope is k. So plot log(seconds) against log(n), fit a straight line through the points, and read off the slope:

| Slope | Growth name we use |
|---|---|
| below 0.5 | O(1) or O(log n) (it's mostly start-up time) |
| 0.5 to 1.35 | O(n) or O(n log n) |
| 1.35 to 1.65 | not sure |
| 1.65 to 2.4 | O(n²) |
| 2.4 to 2.6 | not sure |
| 2.6 to 3.6 | O(n³) |
| above 3.6 | exponential |

![Timing chart: one loop stays under 0.1 s up to n = 200 000; two loops rises steeply with slope about 1.7 and passes the 2 s limit near n = 6 000](images/speed_loglog.png)

This chart is a real run. The orange line (two loops) is straight and steep: slope 1.7, so O(n²). It crosses the 2-second limit before n = 10 000. The blue line (one loop, the reference) stays below 0.1 s all the way to 200 000. It's so fast that we never see its real slope, and we don't need to: we measured it at the biggest size directly.

**Why O(n) and O(n log n) share one name.** Between n = 10^4 and 2×10^5, n log n grows only about 7% faster than n: a slope of about 1.07 instead of 1.00. Normal timing noise is bigger than that. Pretending we can tell them apart would mean guessing. Luckily both are fast enough for every problem in our pool.

**Why ignore runs under 0.1 seconds.** Look at the bottom of the chart: below 0.1 s the time hardly depends on n. It's mostly the time Python needs to start. Those points would drag the slope down, so `loglog_slope` skips them.

---

## 5. Noise

Time the same program twice and you get two different numbers. Other programs on your laptop, the file cache and the CPU's speed changes all get in the way. Three habits make the tool reliable:

1. **Repeat and keep the fastest.** Each size runs 3 times. Something getting in the way can only make a run slower, never faster, so the fastest run is the closest to the truth. (Python's own `timeit` module does the same; see its docs below.)
2. **Look at the trend, not one number.** The slope uses all the long-enough points together.
3. **Leave margins.** The tool only says "too slow" if the predicted time is more than **twice** the limit, and "fast enough" only if it is under **half** the limit. In between it says **"not sure"**. A wrong "too slow" sends a student hunting for a problem that isn't there, so "not sure" is the honest answer when it's close.

You saw noise yourself: the slope of `mentors-11` came out 2.08 in one run and 1.7 in another. Both are still clearly O(n²), because the ranges in section 4 are wide on purpose.

---

## 6. Exponential recursion

`mentors-13` computes edit distance with plain recursion and no memo. A real run:

```
        n    seconds
        8    0.029
       16    0.026
       32    0.029
       64    0.040
      128    did not finish in 4 s
```

From 64 to 128 the time jumped from 0.04 s to more than 4 s, over ×100 for one doubling. No small power of n does that (O(n³) would be ×8). This is the signature of **exponential** growth: each call makes 3 more calls, and the same smaller problems are solved again and again.

For exponential code there are often too few slow points for a slope, so the tool also looks at that jump. The fix the tutor should hint at is **memoisation**: remember each `(i, j)` answer the first time it is computed. Then there are only about n² different calls.

This is why the sizes start at 8 and double. Exponential code already hangs at n = 50, so starting at n = 1000 would tell us nothing except "it hangs".

---

## 7. The prediction and the verdict

If the program finished every size up to `max_n`, we know its time at the biggest input directly. If it stopped early, it's too slow. In between (it finished, but we didn't time the biggest size), we **predict**:

```
time at max_n  ≈  time at the last size × (max_n / last size) ^ slope
```

For example, 1.0 s at n = 50 000 with slope 2 gives 1.0 × (200 000 / 50 000)² = 16 s at the biggest input: too slow.

The tool's answer, which the agent (Task 5) passes on to the student, reads like this (real output for `mentors-11`, with the student's claim "O(n)"):

> At n = 8192 your code did not finish within 4 seconds (the biggest input is n = 200000). Its time grows like O(n²); this problem needs O(n) or O(n log n). You said O(n), but the timings look like O(n²).

Notice what it does **not** say: it doesn't tell the student to use Kadane's algorithm. It gives the evidence; the hint ladder in Week 3 decides how much more to say.

**C++ is timed like a judge times it.** For finding crashes (Task 1) we compile C++ with sanitizers, which make programs 2 to 3 times slower. For timing we compile with `-O2` and no sanitizers, like Codeforces and LeetCode do. That build step is given (`timed_run`).

---

## Appendix: fitting every curve (reading only)

Instead of one slope, you can fit each candidate curve to the timings: time ≈ a + b × f(n) for f(n) = n, n log n, n², and so on. Then pick the curve with the smallest error. The `a` soaks up the start-up time, so small sizes can be used too. This is done with least squares (`numpy.linalg.lstsq`), using relative errors because the times range from 0.03 s to several seconds.

It sounds more precise, but on real laptops it has the same weakness: n and n log n fit almost equally well, so it needs a "not confident" rule just like our "not sure". We use the slope because you can check it by hand with a calculator.

---

## Links

**Start here**
- USACO Guide, Time Complexity: https://usaco.guide/bronze/time-comp (read the section "Common Complexities and Constraints", the table of section 2)

**Core**
- Python docs, `time.perf_counter` (the right clock for timing): https://docs.python.org/3/library/time.html#time.perf_counter
- Python docs, `timeit` (read the note on why the minimum of several repeats is used): https://docs.python.org/3/library/timeit.html

**Optional**
- Competitive Programmer's Handbook (Laaksonen), Chapter 2 "Time complexity", section 2.3 "Estimating efficiency": https://cses.fi/book/book.pdf (a free book; the same idea as section 2, with more examples)
- The appendix above, and `numpy.linalg.lstsq`: https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html
