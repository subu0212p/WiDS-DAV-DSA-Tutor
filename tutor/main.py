"""Midterm Part 1: one tutor for both kinds of doubt.

    "Why does Dijkstra fail with negative edges?"            -> no code: a CONCEPT doubt
        -> Week 1: search the notes, answer with citations
    "My Kadane passes the samples but fails test 7" + code   -> a CODE doubt
        -> Week 2: syntax gate, agent with tools, evidence-based reply

You write three functions:
    route(doubt, code)            "code" or "concept"
    guess_language(code)          "cpp" or "python"
    answer(doubt, code, ...)      one reply, whichever route
Every outside piece is passed in (solve, rag, search), so the tests can use fakes.
"""
from __future__ import annotations

from typing import Callable

NO_MODEL_CONCEPT = ("I can't write an explanation without a language model, but these notes "
                    "answer your question:")
NOTHING_FOUND = "I could not find notes about this. Can you say which algorithm or problem you mean?"


# ----------------------------------------------------------------------------
# You write: route
# ----------------------------------------------------------------------------
def route(doubt: str, code: str | None) -> str:
    """"code" if code is given and is not empty after .strip(), otherwise "concept".
    (The doubt's words don't matter: "my code is slow" without code is still a concept doubt,
    because there is nothing to run.)"""
    # TODO (Midterm)
    return "code" if code and code.strip() else "concept"


# ----------------------------------------------------------------------------
# You write: guess_language
# ----------------------------------------------------------------------------
CPP_SIGNS = ("#include", "int main", "std::", "using namespace", "cout", "cin >>")


def guess_language(code: str) -> str:
    """"cpp" if the code contains any of CPP_SIGNS, otherwise "python"."""
    # TODO (Midterm)
    return "cpp" if any(sign in code for sign in CPP_SIGNS) else "python"


# ----------------------------------------------------------------------------
# You write: answer
# ----------------------------------------------------------------------------
def answer(doubt: str, code: str | None = None, language: str | None = None, problem=None,
           chat: Callable | None = None, solve: Callable | None = None,
           rag: Callable | None = None, search: Callable | None = None) -> str:
    """One reply for any doubt.

    Code doubt (route(...) == "code"):
        language = language or guess_language(code)
        return solve(doubt, code, language, problem, None, chat).reply
        (solve is Week 2's solve_doubt; its arguments are question, code, language, problem,
        claim, chat)
    Concept doubt, with a model (chat is not None):
        out = rag(doubt)       (Week 1: a dict with "answer" and "sources", each source a dict
                                with "n", "doc" and "section")
        return out["answer"] + "\\n\\nSources:" + one line per source: f"\\n[S{n}] {doc} > {section}"
    Concept doubt, no model (chat is None):
        hits = search(doubt, 3)  (a list of (chunk, score); chunk has .title and .section)
        no hits -> return NOTHING_FOUND
        otherwise NO_MODEL_CONCEPT + one line per hit: f"\\n- {chunk.title} > {chunk.section}"
    """
    # TODO (Midterm)
    if route(doubt, code) == "code":
        language = language or guess_language(code)
        return solve(doubt, code, language, problem, None, chat).reply
    if chat is not None:
        out = rag(doubt)
        lines = "".join(f"\n[S{s['n']}] {s['doc']} > {s['section']}" for s in out["sources"])
        return out["answer"] + "\n\nSources:" + lines
    hits = search(doubt, 3)
    if not hits:
        return NOTHING_FOUND
    return NO_MODEL_CONCEPT + "".join(f"\n- {c.title} > {c.section}" for c, _ in hits)


# ----------------------------------------------------------------------------
# Given: the real pieces, for scripts/ask_tutor.py
# ----------------------------------------------------------------------------
def real_pieces(model: str | None = None, no_model: bool = False):
    """(chat, solve, rag, search) wired to Week 1 and Week 2. Given."""
    from tutor.agent import ollama_chat, solve_doubt
    from tutor.tools.registry import notes_search
    chat = None if no_model else ollama_chat(model)

    def rag(question: str) -> dict:
        from tutor.corpus import load_corpus
        from tutor.rag import answer_with_rag
        from tutor.retrievers import make_retriever
        return answer_with_rag(question, make_retriever("bm25", load_corpus()), k=5)

    def search(query: str, k: int):
        return notes_search(query, k=k)

    return chat, solve_doubt, rag, search
