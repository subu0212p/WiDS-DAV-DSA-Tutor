"""Task 1: tests of the OPTIONAL functions (no marks).
Run them with:   pytest tests/week2/test_task1_sandbox_optional.py -v"""

import sys


import pytest


from tutor.tools.sandbox import (check_syntax, classify, cpp_available, run_code,
                                 verify_repair)


ADD_PY = "a, b = map(int, input().split())\nprint(a + b)\n"


ADD_CPP = "#include <iostream>\nint main(){ long long a, b; std::cin >> a >> b; std::cout << a + b << std::endl; }\n"


UNIX = pytest.mark.skipif(sys.platform == "win32", reason="limits need Linux or macOS (use WSL)")


CPP = pytest.mark.skipif(not cpp_available(), reason="g++ is not installed (see the setup guide)")


BROKEN = "n = int(input())\ntotal = 0\nfor i in range(n)\n    total += i\nprint(total)\n"


def test_verify_repair_accepts_a_fix_of_only_the_flagged_line():
    fixed = BROKEN.replace("range(n)\n", "range(n):\n")
    ok, reason = verify_repair(BROKEN, fixed, [3], "python")
    assert ok, reason


def test_verify_repair_rejects_a_repair_that_also_changed_another_line():
    sneaky = BROKEN.replace("range(n)\n", "range(n + 1):\n")  # line 3 fixed AND logic changed
    sneaky = sneaky.replace("total = 0", "total = 1")            # line 2 was not flagged
    ok, reason = verify_repair(BROKEN, sneaky, [3], "python")
    assert not ok and "2" in reason


def test_verify_repair_rejects_a_repair_that_still_does_not_compile():
    still_broken = BROKEN.replace("range(n)\n", "range(n))\n")
    ok, reason = verify_repair(BROKEN, still_broken, [3], "python")
    assert not ok and "compile" in reason

