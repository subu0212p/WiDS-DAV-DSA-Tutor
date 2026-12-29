"""Task 4: the speed checker. "Your code gives right answers, but at the biggest input it would
take about 400 seconds. The limit is 2."

Slow code gives RIGHT answers, so the stress tester (Task 3) can't see it. Here we time the
program at growing input sizes, see how fast the time grows, and predict the time at the
biggest input the problem allows.

You write four functions in this file:
    measure(...)           time the program at growing sizes; stop early when it gets too slow
    loglog_slope(points)   one number for "how fast does the time grow?"
    predict_seconds(...)   the time at the biggest allowed size, from the trend
    check_speed(...)       put it together: growth, prediction, verdict
Everything else is given: the timing run (C++ is built like a judge builds it), the slope
ranges, the table from input limits to needed speed, and the claim reader.

Important: we time the WHOLE program, and every program has to read its input. So anything
faster than O(n), like a binary search, looks like O(n) here. That's fine: a judge's time limit
also sees the whole program.
"""
from __future__ import annotations

import hashlib
import math
import os
import random
import subprocess
import tempfile

import numpy as np

from tutor.tools import sandbox
from tutor.tools.sandbox import run_code

MIN_SECONDS = 0.1      # runs shorter than this are mostly start-up time: too noisy for the slope
REPEATS = 3            # time each size this many times and keep the FASTEST run

# ----------------------------------------------------------------------------
# Given: growth names and slope ranges
# ----------------------------------------------------------------------------
# If time = c * n^k, then log(time) = log(c) + k * log(n): the slope on a log-log plot is k.
# O(n log n) has a slope only a little above 1 (about 1.07 between n = 10^4 and 2*10^5), so on a
# real laptop it can't be told apart from O(n). We don't pretend we can: they share one name.
GROWTH_NAMES = ["O(1) or O(log n)", "O(n) or O(n log n)", "O(n^2)", "O(n^3)", "exponential"]
SLOPE_RANGES = [               # (lowest slope, highest slope, name)
    (-math.inf, 0.5, "O(1) or O(log n)"),
    (0.5, 1.35, "O(n) or O(n log n)"),
    (1.35, 1.65, "not sure"),          # between n log n and n^2: noise, or something like n^1.5
    (1.65, 2.4, "O(n^2)"),
    (2.4, 2.6, "not sure"),
    (2.6, 3.6, "O(n^3)"),
    (3.6, math.inf, "exponential"),    # grows faster than any small power of n
]


def growth_from_slope(slope: float | None) -> str:
    """The growth name for a slope. Given."""
    if slope is None:
        return "too fast to measure"
    for low, high, name in SLOPE_RANGES:
        if low <= slope < high:
            return name
    return "not sure"


def needed_growth(max_n: int) -> str:
    """How fast a solution must be for inputs up to max_n. Given.
    From the USACO Guide table (https://usaco.guide/bronze/time-comp), in our growth names.
    It assumes about 10^8 simple steps per second (C++). Python is 10 to 50 times slower, so in
    Python the limits are tighter than this table says."""
    if max_n <= 20:
        return "exponential"
    if max_n <= 400:
        return "O(n^3)"
    if max_n <= 7500:
        return "O(n^2)"
    return "O(n) or O(n log n)"


def normalize_claim(claim: str) -> str:
    """Turn the ways students write a complexity into one of GROWTH_NAMES. Given.
    "n log n", "O(nlogn)", "O(N)" -> "O(n) or O(n log n)";  "n^2", "O(n*n)", "n²" -> "O(n^2)"."""
    s = claim.lower().replace(" ", "").replace("o(", "").replace(")", "").replace("*", "")
    s = s.replace("²", "^2").replace("³", "^3").replace("lg", "log")
    table = {"1": 0, "logn": 0, "n": 1, "nlogn": 1, "n+m": 1, "n+q": 1, "(n+m)logn": 1,
             "n^2": 2, "nn": 2, "n^2logn": 2, "n^3": 3, "nnn": 3, "2^n": 4, "n!": 4,
             "exponential": 4}
    if s not in table:
        raise ValueError(f"Don't know the complexity '{claim}'. Try for example O(n), O(n log n), O(n^2).")
    return GROWTH_NAMES[table[s]]


# ----------------------------------------------------------------------------
# Given: one timed run. C++ is built with -O2 and no sanitizers, like a judge builds it:
# sanitizers make programs 2 to 3 times slower, which is right for finding crashes (Task 1)
# and wrong for timing.
# ----------------------------------------------------------------------------
TIMING_FLAGS = ["-std=c++17", "-O2"]
_TIMING_CACHE = os.path.join(tempfile.gettempdir(), "dsa_tutor_cpp_timing_cache")


def _compile_for_timing(code: str) -> str | None:
    key = hashlib.sha256(("timing " + code).encode()).hexdigest()[:16]
    exe = os.path.join(_TIMING_CACHE, key, "main")
    if os.path.exists(exe):
        return exe
    os.makedirs(os.path.dirname(exe), exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        src = os.path.join(folder, "main.cpp")
        with open(src, "w", encoding="utf-8") as f:
            f.write(code)
        p = subprocess.run([sandbox.CPP_COMPILER, *TIMING_FLAGS, src, "-o", exe + ".part"],
                           capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return None
    os.replace(exe + ".part", exe)
    return exe


def timed_run(code: str, language: str, input_text: str, time_limit: float) -> tuple[str, float]:
    """Run once and return (verdict, seconds). Given."""
    if language == "python":
        r = run_code(code, "python", input_text, time_limit=time_limit, memory_mb=2048,
                     output_mb=64)
        return r.verdict, r.seconds
    exe = _compile_for_timing(code)
    if exe is None:
        return "CE", 0.0
    with tempfile.TemporaryDirectory() as folder:
        rc, _, err, timed_out, seconds = sandbox._run_with_limits([exe], input_text, folder,
                                                                  time_limit, None, 64)
    return sandbox.classify(rc, err, timed_out), seconds


def size_plan(max_n: int, start: int = 8) -> list[int]:
    """Sizes to try: 8, 16, 32, ... doubling, and finally max_n itself. Given.
    Starting small matters for exponential code, which already hangs at n = 40."""
    sizes, n = [], start
    while n < max_n:
        sizes.append(n)
        n *= 2
    return sizes + [max_n]


# ----------------------------------------------------------------------------
# You write: measure
# ----------------------------------------------------------------------------
def measure(code: str, language: str, gen, sizes: list[int], time_limit: float = 2.0,
            repeats: int = REPEATS, seed: int = 0) -> tuple[list[tuple[int, float]], int | None]:
    """Time the program at each size. Returns (points, stopped_at).

    points:     [(n, seconds), ...] for the sizes that finished
    stopped_at: the first size that did NOT finish in time (or crashed), or None

    rng = random.Random(seed)
    For each n in sizes, in order:
      1. text = gen.format_input(gen.generate(rng, n))     (ONE input per size)
      2. run it `repeats` times with timed_run(code, language, text, time_limit)
         and keep the FASTEST time. (Slower runs are slower because something else got in the
         way: your laptop was busy. The fastest run is the closest to the program's real speed.)
      3. If any run's verdict is not "OK": return (points, n) right away. Bigger sizes
         would only be slower, and we already know enough.
      4. Otherwise add (n, fastest) to points.
    Return (points, None) if every size finished.
    """
    # TODO (Task 4)
    rng = random.Random(seed)
    points = []
    for n in sizes:
        text = gen.format_input(gen.generate(rng, n))
        times = []
        for _ in range(repeats):
            verdict, seconds = timed_run(code, language, text, time_limit)
            if verdict != "OK":
                return points, n
            times.append(seconds)
        points.append((n, min(times)))
    return points, None


# ----------------------------------------------------------------------------
# You write: loglog_slope
# ----------------------------------------------------------------------------
def loglog_slope(points: list[tuple[int, float]]) -> float | None:
    """How fast the time grows, as one number: the slope of log(time) against log(n).

    1. Keep only the points with seconds >= MIN_SECONDS (shorter runs are mostly the time
       Python or the program needs to start, whatever n is).
    2. If fewer than 2 points are left, return None (we can't draw a line through one point).
    3. Otherwise fit a straight line through (log n, log seconds) and return its slope:
           np.polyfit(np.log(ns), np.log(ts), 1)[0]
       About 1 means O(n), 2 means O(n^2), 3 means O(n^3).
    Return a plain float (float(...)), not a numpy number.
    """
    # TODO (Task 4)
    kept = [(n, t) for n, t in points if t >= MIN_SECONDS]
    if len(kept) < 2:
        return None
    ns = [n for n, _ in kept]
    ts = [t for _, t in kept]
    return float(np.polyfit(np.log(ns), np.log(ts), 1)[0])


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: predict_seconds
# ----------------------------------------------------------------------------
def predict_seconds(points: list[tuple[int, float]], slope: float | None, n: int) -> float | None:
    """Estimate the time at size n from the last measured point and the slope.

    - no points                              -> None
    - n is one of the measured sizes          -> its measured time (nothing to predict)
    - slope is None                           -> None (the runs were too short to see a trend)
    - otherwise, with (n_last, t_last) = points[-1]:
          t_last * (n / n_last) ** slope
      If n doubles and the slope is 2, the time goes x4.
    """
    if not points:
        return None
    measured = dict(points)
    if n in measured:
        return measured[n]
    if slope is None:
        return None
    n_last, t_last = points[-1]
    return t_last * (n / n_last) ** slope


# ----------------------------------------------------------------------------
# You write: check_speed
# ----------------------------------------------------------------------------
def check_speed(code: str, language: str, problem, claim: str | None = None,
                sizes: list[int] | None = None) -> dict:
    """Is the code fast enough for the problem's biggest input? Returns a dict with:

      "points", "stopped_at"   from measure(code, language, problem.gen, sizes,
                               time_limit=2 * problem.time_limit)
                               (sizes = size_plan(problem.max_n) when sizes is None)
      "slope"                  loglog_slope(points)
      "growth"                 growth_from_slope(slope)
      "needed"                 problem.growth if it is set, else needed_growth(problem.max_n)
      "predicted"              predict_seconds(points, slope, problem.max_n)
      "limit"                  problem.time_limit
      "claim"                  normalize_claim(claim) if a claim was given, else None
      "verdict"                one of "too slow", "fast enough", "not sure", decided like this:
           - stopped_at is not None                 -> "too slow" (it did not even finish
                                                      a size up to the biggest one in time)
           - predicted is not None and predicted > 2 * limit   -> "too slow"
           - predicted is not None and predicted <= limit / 2  -> "fast enough"
           - otherwise                              -> "not sure" (close to the limit, or no
                                                      trend: better to say so than to guess)
    Why the margins of 2? Laptops differ from judges and timings are noisy. Only say
    "too slow" or "fast enough" when the answer is clear even with that noise.
    """
    # TODO (Task 4)
    if sizes is None:
        sizes = size_plan(problem.max_n)
    limit = problem.time_limit
    points, stopped_at = measure(code, language, problem.gen, sizes, time_limit=2 * limit)
    slope = loglog_slope(points)
    predicted = predict_seconds(points, slope, problem.max_n)

    if stopped_at is not None:
        verdict = "too slow"
    elif predicted is not None and predicted > 2 * limit:
        verdict = "too slow"
    elif predicted is not None and predicted <= limit / 2:
        verdict = "fast enough"
    else:
        verdict = "not sure"

    return {"points": points, "stopped_at": stopped_at, "slope": slope,
            "growth": growth_from_slope(slope),
            "needed": problem.growth or needed_growth(problem.max_n),
            "predicted": predicted, "limit": limit,
            "claim": normalize_claim(claim) if claim else None,
            "verdict": verdict}


def describe_speed(result: dict, max_n: int, claim_text: str | None = None) -> str:
    """The evidence in one or two plain sentences, for the agent (Task 5). Given."""
    parts = []
    if result["stopped_at"] is not None:
        parts.append(f"At n = {result['stopped_at']} your code did not finish within "
                     f"{2 * result['limit']:g} seconds (the biggest input is n = {max_n}).")
    elif result["predicted"] is not None:
        parts.append(f"At the biggest input (n = {max_n}) your code would take about "
                     f"{result['predicted']:.3g} seconds; the limit is {result['limit']:g}.")
    points, stopped = result["points"], result["stopped_at"]
    if stopped is not None and points and points[-1][1] > 0:
        n_last, t_last = points[-1]
        jump = math.log(2 * result["limit"] / t_last) / math.log(stopped / n_last)
        if jump >= 3.6:
            parts.append(f"From n = {n_last} ({t_last:.2f} s) to n = {stopped} (more than "
                         f"{2 * result['limit']:g} s) the time jumped far more than any small "
                         "power of n allows: that usually means exponential growth, like "
                         "recursion that solves the same smaller problem again and again.")
    if result["growth"] not in ("too fast to measure", "not sure"):
        parts.append(f"Its time grows like {result['growth']}; this problem needs "
                     f"{result['needed']}.")
    if result["claim"] and result["growth"] in GROWTH_NAMES and result["claim"] != result["growth"]:
        parts.append(f"You said {claim_text or result['claim']}, but the timings look like "
                     f"{result['growth']}.")
    return " ".join(parts) or "The runs were too short to see a trend: it looks fast."
