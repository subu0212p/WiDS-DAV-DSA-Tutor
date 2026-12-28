"""Task 1: the sandbox. A safe place to run a student's code, in Python or C++.

Every program we run is a stdin -> stdout program, like on Codeforces or LeetCode's
"custom input": it reads its input from standard input and prints its answer.

You write four functions in this file:
    check_syntax(code, language)        does the code even compile? which line is wrong?
    classify(returncode, stderr, ...)   what happened, as one verdict word
    run_code(code, language, input)     run it with limits, return a RunResult
    verify_repair(original, repaired, flagged_lines, language)
                                        did a syntax repair change ONLY the flagged lines?

Everything else in this file is given: the limits, the Python guard and the C++ compile step.
Read them, because the notes ask you about them.

Verdicts (the same words online judges use):
    "OK"   finished normally (exit code 0). It does NOT mean the answer is right.
    "CE"   Compile Error: a syntax problem, the program never started
    "TLE"  Time Limit Exceeded: we had to stop it
    "RE"   Runtime Error: it crashed (exception, sanitizer report, non-zero exit code)
    "MLE"  Memory Limit Exceeded
    "OLE"  Output Limit Exceeded: it printed too much
"""
from __future__ import annotations

import difflib
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass

try:
    import resource  # Linux / macOS only. On Windows, use WSL (see setup/setup_guide.md).
except ImportError:  # pragma: no cover
    resource = None

LANGUAGES = ("python", "cpp")


@dataclass
class RunResult:
    verdict: str            # "OK", "CE", "TLE", "RE", "MLE" or "OLE"
    stdout: str
    stderr: str             # error text: a traceback, a compiler message or a sanitizer report
    returncode: int | None  # None if it never ran (CE) or we stopped it (TLE)
    seconds: float          # wall-clock time of the run (compiling is not counted)

    @property
    def ok(self) -> bool:
        return self.verdict == "OK"


@dataclass
class SyntaxIssue:
    line: int               # 1-based line number in the student's code
    message: str            # the compiler's own words, e.g. "expected ':'"


# ----------------------------------------------------------------------------
# Given: the pieces that keep the computer safe
# ----------------------------------------------------------------------------
# A tiny "launcher" for Python code. It switches on an audit hook (Python calls our function
# before certain dangerous actions; raising an error stops the action) and then runs the
# student's file. Line numbers in error messages stay the same as in the student's code.
# This is a speed bump, not a wall: clever code can get around it (see the notes).
GUARD = '''\
import runpy, sys
BLOCKED = ("socket.", "subprocess.", "os.system", "os.exec", "os.fork", "os.posix_spawn",
           "os.spawn", "ctypes.", "shutil.rmtree")
def guard(event, args):
    if event.startswith(BLOCKED):
        raise PermissionError("blocked by the sandbox: " + event)
sys.addaudithook(guard)
runpy.run_path(sys.argv[1], run_name="__main__")
'''

# C++ is compiled with checks switched on, so that silent bugs become loud crashes:
#   -fsanitize=address            reading or writing memory you don't own
#   -fsanitize=undefined          signed integer overflow, division by zero, bad shifts...
#   -fno-sanitize-recover=all     stop at the first problem (otherwise it only prints a warning)
#   -D_GLIBCXX_DEBUG              vector/string index checks: v[10] on a size-5 vector
#   -g                            keep line numbers, so reports point at the student's line
CPP_FLAGS = ["-std=c++17", "-O1", "-g", "-fsanitize=address,undefined",
             "-fno-sanitize-recover=all", "-D_GLIBCXX_DEBUG"]
CPP_COMPILER = os.environ.get("CXX", "g++")


def cpp_available() -> bool:
    return shutil.which(CPP_COMPILER) is not None


_COMPILE_CACHE = os.path.join(tempfile.gettempdir(), "dsa_tutor_cpp_cache")


def compile_cpp(code: str, folder: str) -> tuple[str | None, str]:
    """Compile `code` into a program. Given.
    Returns (path_to_program, "") on success, or (None, compiler_messages) on failure.

    Compiling with sanitizers takes about a second, and the stress tester (Task 3) runs the same
    code hundreds of times. So each program is compiled once and kept in a cache folder, named
    by a fingerprint (hash) of the code. `folder` is still where the program runs."""
    import hashlib
    key = hashlib.sha256((" ".join([CPP_COMPILER, *CPP_FLAGS]) + "\n" + code).encode()).hexdigest()[:16]
    cache = os.path.join(_COMPILE_CACHE, key)
    exe = os.path.join(cache, "main")
    if os.path.exists(exe):
        return exe, ""
    os.makedirs(cache, exist_ok=True)
    src = os.path.join(folder, "main.cpp")
    with open(src, "w", encoding="utf-8") as f:
        f.write(code)
    tmp_exe = os.path.join(folder, "main")
    p = subprocess.run([CPP_COMPILER, *CPP_FLAGS, src, "-o", tmp_exe],
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        return None, p.stderr
    shutil.copy2(tmp_exe, exe + ".part")
    os.replace(exe + ".part", exe)   # appears in one step, so a half-copied file is never run
    return exe, ""


def _limit_resources(memory_mb: int | None, output_mb: int, cpu_seconds: int):
    """Runs inside the child process just before it starts the program (preexec_fn). Given."""
    os.setsid()  # its own process group, so we can stop it AND anything it started
    if memory_mb is not None:
        mem = memory_mb * 1024 * 1024
        try:
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        except (ValueError, OSError):
            pass        # total memory
    out = output_mb * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_FSIZE, (out, out))          # biggest file = the output
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))  # backup timer


def _run_with_limits(cmd: list[str], input_text: str, folder: str, time_limit: float,
                     memory_mb: int | None, output_mb: int):
    """Run a command with all the limits. Given.
    Returns (returncode, stdout, stderr, timed_out, seconds).

    - a minimal environment, so the program can't read your API keys
    - stdout goes to a FILE, so RLIMIT_FSIZE caps the output
    - on timeout the whole process group is stopped
    """
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8",
           "ASAN_OPTIONS": "detect_leaks=0:handle_abort=1"}   # handle_abort: show the line on a debug-mode stop
    out_path = os.path.join(folder, "stdout.txt")
    preexec = None
    if resource is not None:
        preexec = lambda: _limit_resources(memory_mb, output_mb, int(time_limit) + 1)  # noqa: E731
    timed_out = False
    start = time.perf_counter()
    with open(out_path, "w", encoding="utf-8") as out_file:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=out_file, stderr=subprocess.PIPE,
                             text=True, cwd=folder, env=env, preexec_fn=preexec)
        try:
            _, err = p.communicate(input_text, timeout=time_limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, AttributeError, PermissionError):
                p.kill()
            _, err = p.communicate()
    seconds = time.perf_counter() - start
    with open(out_path, encoding="utf-8", errors="replace") as f:
        out = f.read()
    return (None if timed_out else p.returncode), out, (err or ""), timed_out, seconds


# ----------------------------------------------------------------------------
# You write: check_syntax
# ----------------------------------------------------------------------------
def check_syntax(code: str, language: str = "python") -> list[SyntaxIssue]:
    """Check whether the code compiles, WITHOUT running it. [] means no syntax problems.

    Python: the built-in compile(code, "main.py", "exec") raises SyntaxError if the code is
        broken. The error object has .lineno and .msg. Python stops at the first error, so you
        return a list with one SyntaxIssue. (IndentationError is a kind of SyntaxError.)

    C++: run  g++ -std=c++17 -fsyntax-only -x c++ -   with the code as input (the "-" means
        "read the code from stdin"). Every error line in its messages looks like
            <stdin>:7:23: error: expected ';' before '}' token
        Return one SyntaxIssue per "error:" line, with the line number and the text after
        "error: ". Ignore "warning:" and "note:" lines.
    """
    if language == "python":
        try:
            compile(code, "main.py", "exec")
        except SyntaxError as e:

            return [SyntaxIssue(e.lineno or 1, e.msg)]
        return []
    p = subprocess.run([CPP_COMPILER, "-std=c++17", "-fsyntax-only", "-x", "c++", "-"],
                       input=code, capture_output=True, text=True, timeout=60)
    issues = []
    for line in p.stderr.splitlines():
        m = re.match(r"<stdin>:(\d+):\d+: (?:fatal )?error: (.*)", line)
        if m:
            issues.append(SyntaxIssue(int(m.group(1)), m.group(2)))
    return issues


# ----------------------------------------------------------------------------
# You write: classify
# ----------------------------------------------------------------------------
def classify(returncode: int | None, stderr: str, timed_out: bool) -> str:
    """Turn what happened into one verdict word (for a program that compiled and started).

    - timed_out                                   -> "TLE"
    - returncode 0                                -> "OK"
    - "MemoryError" in stderr                     -> "MLE"  (Python's reaction to RLIMIT_AS)
    - "File too large" in stderr, or killed by
      signal SIGXFSZ                              -> "OLE"  (Python turns RLIMIT_FSIZE into an
                                                     OSError; C++ programs get the signal)
    - killed by signal SIGXCPU (CPU limit)        -> "TLE"
    - killed by SIGKILL with no other clue        -> "MLE"  (the system stopped it for memory)
    - anything else                               -> "RE"   (exceptions, sanitizer reports...)
    On Linux and macOS, a program killed by signal S gets returncode -S.
    Use hasattr(signal, "SIGXFSZ") before using a signal name: Windows doesn't have them.
    """
    def killed_by(name):
        return hasattr(signal, name) and returncode == -getattr(signal, name)

    if timed_out:
        return "TLE"
    if returncode == 0:
        return "OK"
    if "MemoryError" in stderr:
        return "MLE"
    if "File too large" in stderr or killed_by("SIGXFSZ"):
        return "OLE"
    if killed_by("SIGXCPU"):
        return "TLE"
    if killed_by("SIGKILL"):
        return "MLE"
    return "RE"


# ----------------------------------------------------------------------------
# You write: run_code
# ----------------------------------------------------------------------------
def run_code(code: str, language: str = "python", input_text: str = "", time_limit: float = 2.0,
             memory_mb: int = 256, output_mb: int = 1) -> RunResult:
    """Run the code, feed it `input_text`, and return a RunResult.
    Every tool this week runs code through this one function.

    Steps:
      1. Make a fresh temporary folder: with tempfile.TemporaryDirectory() as folder: ...
      2. Build the command:
         Python: if the code doesn't compile (use check_syntax), return verdict "CE" straight
                 away, with the problems in stderr ("line 7: expected ':'"), returncode None
                 and seconds 0. Otherwise write the code to main.py and GUARD to guard.py in
                 the folder, and cmd = [sys.executable, "-I", guard.py, main.py]
                 (-I = isolated mode: Python ignores settings from your environment).
         C++:    exe, messages = compile_cpp(code, folder). If exe is None -> verdict "CE"
                 with the compiler messages in stderr. Otherwise cmd = [exe].
                 Pass memory_mb=None for C++: the address sanitizer needs a huge amount of
                 *reserved* (not used) memory, so a memory limit would break every program.
      3. rc, out, err, timed_out, seconds = _run_with_limits(cmd, input_text, folder, ...)
      4. Return RunResult(classify(rc, err, timed_out), out, err[-4000:], rc, seconds)
    """
    with tempfile.TemporaryDirectory() as folder:
        if language == "python":
            issues = check_syntax(code, "python")
            if issues:
                text = "\n".join(f"line {i.line}: {i.message}" for i in issues)
                return RunResult("CE", "", text, None, 0.0)
            main_py = os.path.join(folder, "main.py")
            guard_py = os.path.join(folder, "guard.py")
            with open(main_py, "w", encoding="utf-8") as f:
                f.write(code)
            with open(guard_py, "w", encoding="utf-8") as f:
                f.write(GUARD)
            cmd = [sys.executable, "-I", guard_py, main_py]
        else:
            exe, messages = compile_cpp(code, folder)
            if exe is None:
                return RunResult("CE", "", messages, None, 0.0)
            cmd = [exe]
            memory_mb = None
        rc, out, err, timed_out, seconds = _run_with_limits(
            cmd, input_text, folder, time_limit, memory_mb, output_mb)
        return RunResult(classify(rc, err, timed_out), out, err[-4000:], rc, seconds)


def run_python(code: str, stdin: str = "", time_limit: float = 2.0, memory_mb: int = 256,
               output_mb: int = 1) -> RunResult:
    """Shortcut used by the other tools: run_code(code, "python", ...). Given."""
    return run_code(code, "python", stdin, time_limit, memory_mb, output_mb)


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: verify_repair
# ----------------------------------------------------------------------------
def changed_lines(original: str, repaired: str) -> set[int]:
    """1-based line numbers of the ORIGINAL code that the repair changed or deleted. Given."""
    a, b = original.splitlines(), repaired.splitlines()
    out = set()
    for tag, i1, i2, _, _ in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            out.update(range(i1 + 1, i2 + 1))
        elif tag == "insert":
            out.add(max(i1, 1))  # an inserted line counts as a change next to line i1
    return out


def verify_repair(original: str, repaired: str, flagged_lines: list[int],
                  language: str = "python") -> tuple[bool, str]:
    """The safety check on a syntax repair (the LLM will propose repairs in Task 5).

    Return (True, "ok") only if BOTH are true:
      1. the repair changed nothing except the flagged lines  (use changed_lines)
      2. the repaired code now compiles                       (check_syntax(...) == [])
    Otherwise return (False, reason), where reason says which rule failed, e.g.
      "changed line 9, which was not flagged"  or  "still does not compile: line 7: ..."
    Why so strict? The repair is a private copy used only to test the LOGIC. If it quietly
    fixed a logic bug too, the tutor would test a different program from the student's.
    """
    # OPTIONAL (Task 1, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return False, "verify_repair is optional and not written yet, so a syntax repair is never trusted"
