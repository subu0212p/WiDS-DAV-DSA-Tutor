"""Load a problem from the shared problem pool in `problems/` (given, nothing to fill in).

Every problem folder has:
    problem.json   statement, input/output format, samples, expected complexity,
                   time_limit, max_n (the biggest input size) and growth (used in Task 4)
    correct.py     a correct, efficient solution (the "reference")
    brute.py       a slow but obviously correct solution (used by the stress tester)
    gen.py         generate(rng, n) -> a random test case as a Python object
                   format_input(case) -> the text a program reads from stdin
                   is_valid(case) -> does the case follow the problem's rules?
"""
from __future__ import annotations

import importlib.util
import json
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from tutor import config

PROBLEMS_DIR = config.ROOT / "problems"
EXTRA_DIR = config.ROOT / "midterm" / "problems"   # the midterm's extra problems (some have no brute.py)


@dataclass
class Problem:
    id: str
    title: str
    statement: str
    input_format: str
    output_format: str
    constraints: str
    samples: list[dict]
    complexity: str
    correct: str          # source code of correct.py
    brute: str            # source code of brute.py
    gen: ModuleType       # the gen.py module
    time_limit: float = 2.0       # seconds, like a judge
    max_n: int | None = None      # the biggest size gen.generate(rng, n) can be asked for
    growth: str | None = None     # how the reference grows with n, in Task 4's words

    def describe(self) -> str:
        """The problem as a student would see it (used in LLM prompts)."""
        samples = "\n".join(f"Sample input:\n{s['input']}Sample output:\n{s['output']}"
                            for s in self.samples)
        return (f"# {self.title}\n{self.statement}\n\nInput: {self.input_format}\n"
                f"Output: {self.output_format}\nConstraints: {self.constraints}\n\n{samples}")


def load_module(path: Path, name: str = "gen") -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "is_valid"):
        module.is_valid = lambda case: True
    return module


def load_problem(problem_id: str) -> Problem:
    folder = PROBLEMS_DIR / problem_id
    if not folder.exists() and (EXTRA_DIR / problem_id).exists():
        folder = EXTRA_DIR / problem_id
    if not folder.exists():
        raise FileNotFoundError(f"No problem '{problem_id}'. Available: {', '.join(list_problems())}")
    meta = json.loads((folder / "problem.json").read_text(encoding="utf-8"))
    return Problem(id=problem_id, title=meta["title"], statement=meta["statement"],
                   input_format=meta["input_format"], output_format=meta["output_format"],
                   constraints=meta["constraints"], samples=meta["samples"],
                   complexity=meta["complexity"],
                   correct=(folder / "correct.py").read_text(encoding="utf-8"),
                   brute=(folder / "brute.py").read_text(encoding="utf-8") if (folder / "brute.py").exists() else "",
                   gen=load_module(folder / "gen.py", f"gen_{problem_id.replace('-', '_')}"),
                   time_limit=meta.get("time_limit", 2.0), max_n=meta.get("max_n"),
                   growth=meta.get("growth"))


def list_problems() -> list[str]:
    return sorted(p.name for p in PROBLEMS_DIR.iterdir() if (p / "problem.json").exists())
