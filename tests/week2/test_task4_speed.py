"""Task 4: the speed checker. Most tests use made-up timings, so they are fast and never flaky.
A few really time small programs, with wide margins.
Run them with:   pytest tests/week2/test_task4_speed.py -v"""
from types import SimpleNamespace

import pytest

import tutor.tools.complexity as cx
from tutor.problems import load_problem
from tutor.tools.complexity import (check_speed, describe_speed, loglog_slope, measure,
                                    predict_seconds)

MAX_SUB = load_problem("max-subarray-sum")
TWO_LOOPS = ("n = int(input())\na = list(map(int, input().split()))\nbest = a[0]\n"
             "for i in range(n):\n    s = 0\n    for j in range(i, n):\n        s += a[j]\n"
             "        best = max(best, s)\nprint(best)\n")


def fake_runs(monkeypatch, results):
    """Make timed_run return the given (verdict, seconds) pairs, one per call."""
    it = iter(results)
    monkeypatch.setattr(cx, "timed_run", lambda code, language, text, time_limit: next(it))


def reference_predict(monkeypatch):
    """predict_seconds is optional, so the check_speed tests use this reference version
    instead of yours: check_speed is graded on its own."""
    def predict(points, slope, n):
        if not points:
            return None
        for size, sec in points:
            if size == n:
                return sec
        if slope is None:
            return None
        n_last, t_last = points[-1]
        return t_last * (n / n_last) ** slope
    monkeypatch.setattr(cx, "predict_seconds", predict)


# ---------------- measure ----------------
def test_measure_keeps_the_fastest_of_the_repeats(monkeypatch):
    fake_runs(monkeypatch, [("OK", 0.5), ("OK", 0.2), ("OK", 0.9),
                            ("OK", 1.1), ("OK", 1.0), ("OK", 1.3)])
    points, stopped = measure("code", "python", MAX_SUB.gen, [100, 200], repeats=3)
    assert points == [(100, 0.2), (200, 1.0)] and stopped is None


def test_measure_stops_at_the_first_size_that_does_not_finish(monkeypatch):
    fake_runs(monkeypatch, [("OK", 0.1), ("OK", 0.1), ("OK", 0.4), ("TLE", 4.0)])
    points, stopped = measure("code", "python", MAX_SUB.gen, [100, 200, 400, 800], repeats=2)
    assert points == [(100, 0.1)] and stopped == 200


def test_measure_really_times_a_program():
    points, stopped = measure(MAX_SUB.correct, "python", MAX_SUB.gen, [1000, 4000], repeats=2)
    assert stopped is None and [n for n, _ in points] == [1000, 4000]
    assert all(0 < t < 2 for _, t in points)


# ---------------- loglog_slope ----------------
def test_slope_of_a_square_law_is_2():
    points = [(n, 1e-8 * n * n) for n in (10_000, 20_000, 40_000, 80_000)]
    assert loglog_slope(points) == pytest.approx(2.0, abs=1e-6)


def test_slope_ignores_runs_that_are_too_short():
    points = [(10, 0.03), (20, 0.03), (1000, 0.2), (2000, 0.4), (4000, 0.8)]
    assert loglog_slope(points) == pytest.approx(1.0, abs=1e-6)


def test_slope_is_None_without_two_long_enough_runs():
    assert loglog_slope([(10, 0.03), (20, 0.04), (40, 0.5)]) is None
    assert loglog_slope([]) is None


def test_slope_is_a_plain_float():
    assert type(loglog_slope([(1000, 0.2), (2000, 0.8)])) is float


# ---------------- predict_seconds ----------------


# ---------------- check_speed ----------------
PROBLEM = SimpleNamespace(gen=MAX_SUB.gen, time_limit=2.0, max_n=200_000, growth="O(n) or O(n log n)")


def fake_measure(monkeypatch, points, stopped):
    monkeypatch.setattr(cx, "measure", lambda *a, **k: (points, stopped))


def test_check_speed_too_slow_when_a_size_does_not_finish(monkeypatch):
    reference_predict(monkeypatch)
    fake_measure(monkeypatch, [(4096, 0.7), (8192, 2.8)], 16384)
    r = check_speed("code", "python", PROBLEM)
    assert r["verdict"] == "too slow" and r["growth"] == "O(n^2)"
    assert r["needed"] == "O(n) or O(n log n)" and r["limit"] == 2.0


def test_check_speed_too_slow_when_the_prediction_is_far_over_the_limit(monkeypatch):
    reference_predict(monkeypatch)
    fake_measure(monkeypatch, [(25_000, 0.25), (50_000, 1.0)], None)
    assert check_speed("code", "python", PROBLEM)["verdict"] == "too slow"


def test_check_speed_fast_enough_when_the_biggest_size_is_quick(monkeypatch):
    reference_predict(monkeypatch)
    fake_measure(monkeypatch, [(100_000, 0.05), (200_000, 0.09)], None)
    r = check_speed("code", "python", PROBLEM, claim="O(n)")
    assert r["verdict"] == "fast enough" and r["predicted"] == 0.09
    assert r["claim"] == "O(n) or O(n log n)"


def test_check_speed_not_sure_when_close_to_the_limit(monkeypatch):
    reference_predict(monkeypatch)
    fake_measure(monkeypatch, [(100_000, 0.8), (200_000, 1.6)], None)
    assert check_speed("code", "python", PROBLEM)["verdict"] == "not sure"


def test_check_speed_really_tells_one_loop_from_two_loops(monkeypatch):
    reference_predict(monkeypatch)
    small = SimpleNamespace(gen=MAX_SUB.gen, time_limit=1.0, max_n=20_000, growth=None)
    slow = check_speed(TWO_LOOPS, "python", small)
    fast = check_speed(MAX_SUB.correct, "python", small)
    assert slow["verdict"] == "too slow" and fast["verdict"] == "fast enough"
    assert "did not finish" in describe_speed(slow, 20_000) or "would take" in describe_speed(slow, 20_000)
