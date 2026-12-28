"""Task 4: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task4_speed_optional.py -v"""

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


def test_predict_uses_the_slope_from_the_last_point():
    points = [(1000, 0.25), (2000, 1.0)]
    assert predict_seconds(points, 2.0, 4000) == pytest.approx(4.0)
    assert predict_seconds(points, 2.0, 200_000) == pytest.approx(10_000.0)


def test_predict_returns_the_measured_time_for_a_measured_size():
    assert predict_seconds([(1000, 0.05), (200_000, 0.09)], None, 200_000) == 0.09


def test_predict_is_None_without_points_or_slope():
    assert predict_seconds([], 1.0, 10) is None
    assert predict_seconds([(1000, 0.04)], None, 200_000) is None


PROBLEM = SimpleNamespace(gen=MAX_SUB.gen, time_limit=2.0, max_n=200_000, growth="O(n) or O(n log n)")


def fake_measure(monkeypatch, points, stopped):
    monkeypatch.setattr(cx, "measure", lambda *a, **k: (points, stopped))

