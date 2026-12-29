"""Task 3: the stress tester. It finds a SMALL input on which the student's code is wrong.

The idea (used by every competitive programmer):
    brute force  = slow but surely correct      (for example: try every subarray)
    student code = fast but maybe wrong
    generator    = makes random small inputs     (problems/<id>/gen.py)
Run both programs on hundreds of random inputs. The first input where they disagree is a bug
you can SHOW: "on the input 3 / -3 -1 -2 your code prints 0, the answer is -1".

You write four functions in this file:
    stress_test(...)       random small inputs until the student and the brute force disagree
    shrink(...)            make a failing input as small as possible
    big_values_test(...)   a few inputs with the largest allowed numbers (overflow!)
    accept_brute(...)      only trust a brute force that passes every sample test
Everything else is given: check_case, the shrink candidates, the LLM brute-force writer and the
LeetCode wrapper. Read them, the notes ask about them.
"""
from __future__ import annotations

import json
import random
import re
import time
from dataclasses import dataclass
from typing import Callable, Iterator

from tutor.tools.sandbox import run_code

MAX_TESTS = 300        # at most this many random inputs per doubt...
TIME_BUDGET = 20.0     # ...or this many seconds, whichever comes first


class BruteForceError(Exception):
    """The brute force itself is broken (crashed, too slow, or failed a sample).
    Then no comparison can be trusted, so we stop instead of blaming the student."""


@dataclass
class Counterexample:
    case: object          # the Python object from gen.generate (before it is turned into text)
    input: str            # the text given to both programs
    expected: str         # what the brute force printed
    got: str              # what the student's program printed (or its error text)
    verdict: str          # the student's verdict: "OK" (but a wrong answer), "RE", "TLE", ...
    tests_run: int = 0    # how many random inputs it took to find it
    shrink_steps: int = 0  # how many times shrinking made it smaller
    found_by: str = "random small inputs"   # or "big values"

    def describe(self) -> str:
        what = (f"printed:\n{self.got.strip() or '(nothing)'}" if self.verdict == "OK"
                else f"ended with {self.verdict}:\n{self.got.strip()[-400:]}")
        return (f"Input:\n{self.input.strip()}\nExpected output:\n{self.expected.strip()}\n"
                f"Your code {what}")


def outputs_match(expected: str, got: str) -> bool:
    """Compare two outputs word by word, like most judges. Given."""
    return expected.split() == got.split()


def check_case(code: str, language: str, brute: str, gen, case,
               time_limit: float = 2.0) -> Counterexample | None:
    """Run one test case through both programs. Given.
    Returns a Counterexample if the student is wrong on it (wrong output, crash or timeout),
    None if the student is right. Raises BruteForceError if the brute force itself fails."""
    text = gen.format_input(case)
    b = run_code(brute, "python", text, time_limit=time_limit * 5)
    if b.verdict != "OK":
        raise BruteForceError(f"the brute force gave {b.verdict} on input:\n{text}\n{b.stderr[-500:]}")
    s = run_code(code, language, text, time_limit=time_limit)
    if s.verdict == "OK" and outputs_match(b.stdout, s.stdout):
        return None
    return Counterexample(case, text, b.stdout, s.stdout if s.verdict == "OK" else s.stderr,
                          s.verdict)


# ----------------------------------------------------------------------------
# You write: stress_test
# ----------------------------------------------------------------------------
def stress_test(code: str, language: str, brute: str, gen, n_tests: int = MAX_TESTS,
                max_n: int = 8, seed: int = 0, time_limit: float = 2.0,
                time_budget: float = TIME_BUDGET) -> Counterexample | None:
    """Random small inputs until the student's code disagrees with the brute force.

    rng = random.Random(seed)   (the same seed gives the same inputs, so a run can be repeated)
    start = time.perf_counter()
    For each test t = 0, 1, ..., n_tests - 1:
      1. If time.perf_counter() - start > time_budget: stop and return None.
      2. n = 1 + t * max_n // n_tests   (sizes start at 1 and grow slowly to max_n, so the
                                         FIRST failure found is already small)
      3. case = gen.generate(rng, n)
      4. cex = check_case(code, language, brute, gen, case, time_limit)
      5. If cex is not None: set cex.tests_run = t + 1 and return it.
    If every test passes, return None. (That is evidence the code is right, not proof.)
    """
    # TODO (Task 3)
    rng = random.Random(seed)
    start = time.perf_counter()
    for t in range(n_tests):
        if time.perf_counter() - start > time_budget:
            return None
        n = 1 + t * max_n // n_tests
        case = gen.generate(rng, n)
        cex = check_case(code, language, brute, gen, case, time_limit)
        if cex is not None:
            cex.tests_run = t + 1
            return cex
    return None


# ----------------------------------------------------------------------------
# You write: shrink   (the candidates are given)
# ----------------------------------------------------------------------------
def shrink_candidates(case) -> Iterator:
    """Every "one step smaller" version of a test case, biggest cut first. Given.
    - a number x: 0, then x // 2 (toward zero), then one step toward zero. Only smaller ones.
    - a string or list: drop the first half, drop the second half, drop each single item;
      for a list, also each item replaced by ITS smaller versions.
    - a tuple (like (array, k)): each part replaced by its smaller versions (keeps its length).
    """
    if isinstance(case, bool):
        return
    if isinstance(case, int):
        seen = set()
        half = abs(case) // 2 * (1 if case > 0 else -1)
        step = case - 1 if case > 0 else case + 1
        for c in (0, half, step):
            if abs(c) < abs(case) and c not in seen:
                seen.add(c)
                yield c
        return
    if isinstance(case, (str, list)):
        n = len(case)
        if n >= 2:
            yield case[n // 2:]
            yield case[:n // 2]
        for i in range(n):
            yield case[:i] + case[i + 1:]
        if isinstance(case, list):
            for i, x in enumerate(case):
                for smaller in shrink_candidates(x):
                    yield case[:i] + [smaller] + case[i + 1:]
        return
    if isinstance(case, tuple):
        for i, x in enumerate(case):
            for smaller in shrink_candidates(x):
                yield case[:i] + (smaller,) + case[i + 1:]


def shrink(case, still_fails: Callable[[object], bool], max_tries: int = 2000):
    """Make a failing case as small as possible. Returns (smallest_case, steps).

    Greedy loop:
      steps = 0, tries = 0
      repeat:
        go through shrink_candidates(case) in order; count each one in `tries`;
        at the FIRST candidate where still_fails(candidate) is True:
            case = candidate, steps += 1, and start again from the top with the new case
        if no candidate fails (or tries reaches max_tries): stop
      return case, steps
    `still_fails` is a function you are given: it runs the student and the brute force on the
    candidate and says whether the student is still wrong.
    """
    # TODO (Task 3)
    steps = tries = 0
    improved = True
    while improved:
        improved = False
        for candidate in shrink_candidates(case):
            if tries >= max_tries:
                return case, steps
            tries += 1
            if still_fails(candidate):
                case = candidate
                steps += 1
                improved = True
                break
    return case, steps


def case_size(case) -> int:
    """How big is a test case? Counts every number and character inside it. Given."""
    if isinstance(case, (int, float)):
        return 1
    if isinstance(case, str):
        return max(1, len(case))
    if isinstance(case, (list, tuple)):
        return sum(case_size(x) for x in case)
    return 1


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: big_values_test
# ----------------------------------------------------------------------------
def big_values_test(code: str, language: str, brute: str, gen, n_tests: int = 12,
                    max_n: int = 6, seed: int = 0, time_limit: float = 2.0) -> Counterexample | None:
    """A few small inputs that use the LARGEST allowed numbers (gen.generate_big).

    Some problems have no generate_big (big numbers make no sense there, or the brute force
    can't handle them). Then return None straight away: use hasattr(gen, "generate_big").
    Otherwise, like stress_test but simpler:
      rng = random.Random(seed)
      for t in range(n_tests): n = 1 + t % max_n, case = gen.generate_big(rng, n),
                               cex = check_case(...); if cex: set cex.tests_run = t + 1,
                               cex.found_by = "big values", and return it
      return None
    """
    if not hasattr(gen, "generate_big"):
        return None
    rng = random.Random(seed)
    for t in range(n_tests):
        case = gen.generate_big(rng, 1 + t % max_n)
        cex = check_case(code, language, brute, gen, case, time_limit)
        if cex is not None:
            cex.tests_run = t + 1
            cex.found_by = "big values"
            return cex
    return None


def find_counterexample(code: str, language: str, brute: str, gen, n_tests: int = MAX_TESTS,
                        max_n: int = 8, seed: int = 0, time_limit: float = 2.0,
                        time_budget: float = TIME_BUDGET) -> Counterexample | None:
    """The whole stress tester, as the tutor uses it. Given (it uses your three functions).
    1. random small inputs (stress_test); if nothing is found, big values (big_values_test)
    2. shrink what was found. A candidate "still fails" only if it follows the problem's rules
       (gen.is_valid) AND the student is still wrong on it: a student can't be wrong on an
       input the problem says can never happen.
    """
    cex = stress_test(code, language, brute, gen, n_tests=n_tests, max_n=max_n, seed=seed,
                      time_limit=time_limit, time_budget=time_budget)
    if cex is None:
        cex = big_values_test(code, language, brute, gen, seed=seed, time_limit=time_limit)
    if cex is None:
        return None

    def still_fails(c):
        return gen.is_valid(c) and check_case(code, language, brute, gen, c, time_limit) is not None

    small, steps = shrink(cex.case, still_fails, max_tries=300)
    best = check_case(code, language, brute, gen, small, time_limit) or cex
    best.tests_run, best.shrink_steps, best.found_by = cex.tests_run, steps, cex.found_by
    return best


# ----------------------------------------------------------------------------
# Where the brute force comes from
# ----------------------------------------------------------------------------
BRUTE_PROMPT = """Write a BRUTE FORCE Python program for the problem below.
It must be obviously correct, even if it is very slow: try every possibility and follow the
definition literally. Inputs will be tiny. Read from stdin and print to stdout, in exactly the
input and output format described. Reply with only the code, in one ```python block.

{problem}"""


def extract_code(reply: str) -> str:
    """The code inside the first ``` block of an LLM reply (or the whole reply if none). Given."""
    m = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", reply, re.S)
    return m.group(1) if m else reply.strip()


def llm_write_brute(problem) -> str:
    """Ask the LLM (Ollama) to write a brute force for the problem. Given.
    Small models often get it wrong, which is why accept_brute exists."""
    from tutor import llm
    reply = llm.ask(BRUTE_PROMPT.format(problem=problem.describe()),
                    system="You write simple, correct Python programs.")
    return extract_code(reply)


# ----------------------------------------------------------------------------
# Optional (no marks), you may write: accept_brute
# ----------------------------------------------------------------------------
def accept_brute(brute: str, problem) -> tuple[bool, str]:
    """Only trust a brute force that gives the right output on EVERY sample test.

    problem.samples is a list like [{"input": "3\\n1 2 3\\n", "output": "6\\n"}, ...]
    - no samples at all              -> (False, "no sample tests to check the brute force with")
    - for sample number i (from 1):
        r = run_code(brute, "python", sample["input"], time_limit=10)
        verdict not OK               -> (False, f"sample {i}: the brute force ended with {r.verdict}")
        output differs               -> (False, f"sample {i}: expected {sample['output'].strip()!r}, "
                                                f"the brute force printed {r.stdout.strip()!r}")
    - all samples right              -> (True, "ok")
    Why so strict? A wrong brute force makes the tutor tell a CORRECT student they have a bug.
    That is the worst thing a tutor can do.
    """
    # OPTIONAL (Task 3, no marks): the line below is a stand-in so the tutor still runs.
    # Replace it with your own code if you want to go further.
    return False, "accept_brute is optional and not written yet, so a model-written brute force is not used"


def get_brute(problem, writer: Callable = llm_write_brute, attempts: int = 2) -> str:
    """The brute force to compare against. Given.
    - a problem from our pool has a checked brute.py: use it
    - otherwise ask the LLM (up to `attempts` times) and keep the first one accept_brute accepts
    - if none is accepted, raise BruteForceError: better no answer than a wrong accusation
    `writer` can be swapped for a fake in the tests, so they run without Ollama."""
    if getattr(problem, "brute", ""):
        return problem.brute
    reasons = []
    for _ in range(attempts):
        brute = writer(problem)
        ok, reason = accept_brute(brute, problem)
        if ok:
            return brute
        reasons.append(reason)
    raise BruteForceError("could not get a trustworthy brute force: " + "; ".join(reasons))


# ----------------------------------------------------------------------------
# LeetCode format (Python only). Given.
# ----------------------------------------------------------------------------
def is_leetcode(code: str) -> bool:
    return re.search(r"^class Solution\b", code, re.M) is not None


def leetcode_method(code: str) -> str:
    """The method LeetCode would call: the public method of Solution that the other methods do
    not call themselves (helpers like dfs are called as self.dfs(...)). Given."""
    names = [n for n in re.findall(r"^\s+def (\w+)\(self", code, re.M) if not n.startswith("_")]
    if not names:
        raise ValueError("no method found in class Solution")
    entry = [n for n in names if f"self.{n}(" not in code]
    return (entry or names)[0]


def wrap_leetcode(code: str, method: str | None = None) -> str:
    """Turn LeetCode-style code (class Solution, no input reading) into a normal
    stdin -> stdout program, so the sandbox and the stress tester can run it. Given.

    The input format is LeetCode's own "custom testcase" format: one argument per line, written
    as JSON, for example
        [-2,1,-3,4,-1,2,1,-5,4]
        3
    The output is the return value as compact JSON ([1,2] not [1, 2]), so outputs compare cleanly.
    """
    method = method or leetcode_method(code)
    header = ("import json, sys\nfrom typing import *\nimport collections, heapq, bisect, math, "
              "itertools, functools\nfrom collections import *\n\n")
    footer = f"""


args = [json.loads(line) for line in sys.stdin.read().splitlines() if line.strip()]
print(json.dumps(Solution().{method}(*args), separators=(",", ":")))
"""
    return header + code.rstrip() + footer
