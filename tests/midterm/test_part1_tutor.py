"""Midterm Part 1: one tutor for both kinds of doubt. All outside pieces are fakes, so these
tests need no model, no corpus and run in a moment.
Run them with:   pytest tests/midterm/test_part1_tutor.py -v"""
from types import SimpleNamespace

from tutor.main import NO_MODEL_CONCEPT, NOTHING_FOUND, answer, guess_language, route

CPP = "#include <iostream>\nint main() { int n; std::cin >> n; }\n"
PY = "n = int(input())\nprint(n * 2)\n"


class FakeSolve:
    def __init__(self):
        self.calls = []

    def __call__(self, question, code, language, problem, claim, chat):
        self.calls.append((question, code, language, problem, claim, chat))
        return SimpleNamespace(reply=f"WEEK 2 REPLY ({language})")


def fake_rag(question):
    return {"answer": f"Because of negative edges. [S1]",
            "sources": [{"n": 1, "doc": "Dijkstra", "section": "Proof"},
                        {"n": 2, "doc": "Bellman-Ford", "section": "Idea"}]}


def fake_search(query, k):
    chunk = SimpleNamespace(title="Dijkstra Algorithm", section="Proof")
    return [(chunk, 3.2)][:k]


def never(*args, **kwargs):
    raise AssertionError("this piece should not be called")


# ---------------- route ----------------
def test_route_code_when_code_is_given():
    assert route("why wrong answer?", PY) == "code"


def test_route_concept_without_code_even_if_the_doubt_talks_about_code():
    assert route("my code is slow, why?", None) == "concept"
    assert route("my code is slow, why?", "  \n ") == "concept"


# ---------------- guess_language ----------------
def test_guess_language():
    assert guess_language(CPP) == "cpp"
    assert guess_language(PY) == "python"
    assert guess_language("using namespace std;\n") == "cpp"


# ---------------- answer ----------------
def test_answer_code_doubt_goes_to_week2_with_the_right_arguments():
    solve = FakeSolve()
    chat = object()
    reply = answer("fails test 7", PY, None, "PROBLEM", chat, solve, never, never)
    assert reply == "WEEK 2 REPLY (python)"
    assert solve.calls == [("fails test 7", PY, "python", "PROBLEM", None, chat)]


def test_answer_guesses_cpp_and_respects_a_given_language():
    solve = FakeSolve()
    assert answer("crash", CPP, None, None, None, solve, never, never) == "WEEK 2 REPLY (cpp)"
    assert answer("crash", CPP, "python", None, None, solve, never, never) == "WEEK 2 REPLY (python)"


def test_answer_concept_doubt_with_a_model_uses_week1_and_lists_sources():
    reply = answer("why does dijkstra fail?", None, None, None, object(), never, fake_rag, never)
    assert reply == ("Because of negative edges. [S1]\n\nSources:"
                     "\n[S1] Dijkstra > Proof\n[S2] Bellman-Ford > Idea")


def test_answer_concept_doubt_without_a_model_lists_notes():
    reply = answer("why does dijkstra fail?", None, None, None, None, never, never, fake_search)
    assert reply == NO_MODEL_CONCEPT + "\n- Dijkstra Algorithm > Proof"


def test_answer_concept_doubt_without_a_model_and_no_notes():
    reply = answer("what is love?", None, None, None, None, never, never, lambda q, k: [])
    assert reply == NOTHING_FOUND
