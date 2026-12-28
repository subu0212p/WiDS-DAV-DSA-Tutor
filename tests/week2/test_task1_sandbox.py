"""Task 1: the sandbox. These tests really run small programs, so they take some seconds.
Run them with:   pytest tests/week2/test_task1_sandbox.py -v
Windows: run them inside WSL (see setup/setup_guide.md, "Week 2: C++ and Windows")."""
import sys

import pytest

from tutor.tools.sandbox import (check_syntax, classify, cpp_available, run_code,
                                 verify_repair)

ADD_PY = "a, b = map(int, input().split())\nprint(a + b)\n"
ADD_CPP = "#include <iostream>\nint main(){ long long a, b; std::cin >> a >> b; std::cout << a + b << std::endl; }\n"
UNIX = pytest.mark.skipif(sys.platform == "win32", reason="limits need Linux or macOS (use WSL)")
CPP = pytest.mark.skipif(not cpp_available(), reason="g++ is not installed (see the setup guide)")


# ---------------- Python: the six verdicts ----------------
def test_python_correct_program_gets_OK_and_reads_input():
    r = run_code(ADD_PY, "python", "2 3\n")
    assert r.verdict == "OK" and r.stdout.strip() == "5" and r.returncode == 0
    assert 0 < r.seconds < 2


def test_python_crash_gets_RE_with_the_error_text():
    r = run_code("print(1 // 0)\n", "python")
    assert r.verdict == "RE" and r.returncode != 0
    assert "ZeroDivisionError" in r.stderr


def test_python_infinite_loop_gets_TLE_and_is_stopped_on_time():
    r = run_code("while True:\n    pass\n", "python", time_limit=0.5)
    assert r.verdict == "TLE" and r.returncode is None
    assert r.seconds < 2, "the program must be stopped at the time limit"


@UNIX
def test_python_huge_list_gets_MLE():
    r = run_code("x = [0] * (10 ** 9)\n", "python", memory_mb=128)
    assert r.verdict == "MLE"


@UNIX
def test_python_printing_forever_gets_OLE():
    r = run_code("while True:\n    print('spam' * 100)\n", "python", time_limit=5, output_mb=1)
    assert r.verdict == "OLE"


def test_python_missing_colon_gets_CE_and_never_runs():
    code = "n = int(input())\ntotal = 0\nfor i in range(n)\n    total += i\nprint(total)\n"
    r = run_code(code, "python", "5\n")
    assert r.verdict == "CE" and r.returncode is None
    assert "line 3" in r.stderr


# ---------------- check_syntax ----------------
def test_check_syntax_finds_the_line_of_a_python_error():
    code = "x = 1\ny = (2 +\nprint(x)\n"
    issues = check_syntax(code, "python")
    assert len(issues) == 1 and issues[0].line in (2, 3)
    assert issues[0].message


def test_check_syntax_returns_nothing_for_good_code():
    assert check_syntax(ADD_PY, "python") == []


@CPP
def test_check_syntax_finds_a_cpp_error_and_its_line():
    code = "#include <iostream>\nint main() {\n    int x = 5\n    std::cout << x;\n}\n"
    issues = check_syntax(code, "cpp")
    assert issues and issues[0].line in (3, 4)
    assert check_syntax(ADD_CPP, "cpp") == []


# ---------------- C++ ----------------
@CPP
def test_cpp_correct_program_gets_OK():
    r = run_code(ADD_CPP, "cpp", "2 3\n")
    assert r.verdict == "OK" and r.stdout.strip() == "5"


@CPP
def test_cpp_compile_error_gets_CE():
    r = run_code("int main() { return 0 }\n", "cpp")
    assert r.verdict == "CE" and "error" in r.stderr


@CPP
def test_cpp_integer_overflow_is_caught_and_names_the_line():
    code = ("#include <iostream>\n"
            "int main() {\n"
            "    int lo, hi; std::cin >> lo >> hi;\n"
            "    int mid = (lo + hi) / 2;\n"
            "    std::cout << mid << std::endl;\n"
            "}\n")
    assert run_code(code, "cpp", "1 9\n").stdout.strip() == "5"
    r = run_code(code, "cpp", "2147483647 2147483647\n")
    assert r.verdict == "RE", "without the sanitizer this overflow passes silently"
    assert "overflow" in r.stderr and "main.cpp:4" in r.stderr


@CPP
def test_cpp_vector_out_of_range_gets_RE():
    code = ("#include <vector>\n#include <iostream>\n"
            "int main() { std::vector<int> v(5); int i; std::cin >> i; std::cout << v[i]; }\n")
    assert run_code(code, "cpp", "2\n").verdict == "OK"
    assert run_code(code, "cpp", "10\n").verdict == "RE"


@CPP
def test_cpp_infinite_loop_gets_TLE():
    r = run_code("int main() { volatile int x = 0; while (true) x++; }\n", "cpp", time_limit=0.5)
    assert r.verdict == "TLE" and r.seconds < 3


# ---------------- verify_repair ----------------
BROKEN = "n = int(input())\ntotal = 0\nfor i in range(n)\n    total += i\nprint(total)\n"


# ---------------- classify on its own ----------------
def test_classify_rules():
    assert classify(None, "", True) == "TLE"
    assert classify(0, "", False) == "OK"
    assert classify(1, "MemoryError", False) == "MLE"
    assert classify(1, "OSError: [Errno 27] File too large", False) == "OLE"
    assert classify(1, "Traceback ... ValueError", False) == "RE"
