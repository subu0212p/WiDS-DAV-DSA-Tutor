# Week 1: Give the Bot a Memory 

Welcome! This week we build the tutor's **knowledge base**: the part that looks things up in trusted notes before answering.

## The idea in one picture

Think of an **open-book exam**.

- A student answering **from memory** can confidently write something wrong.
- A student who **opens the right page of the textbook first**, then answers, is much more reliable, and can show where the answer came from.

A plain LLM is the first student. This week we turn it into the second one. The technique is called **RAG** (Retrieval-Augmented Generation): *find* the right page, then *answer* from it.

```
 "Why does Dijkstra fail with negative edges?"
                 │
     ① Search the notes (BM25 / embeddings)
                 │
     ② Top 5 chunks:  [S1] Bellman-Ford > Introduction
                      [S2] Dijkstra > Proof ...
                 │
     ③ LLM answers using ONLY those chunks, citing them:
        "Dijkstra assumes a finished vertex never gets a shorter
         distance later, which breaks with negative edges [S2].
         Use Bellman-Ford instead [S1]."
```

## By the end of this week you can explain, in your own words:

1. What an LLM does (next-token prediction) and **why it hallucinates**
2. How your code talks to an LLM through an **API**
3. Why we cut documents into **chunks**, and why *where* we cut matters
4. How **keyword search (BM25)** decides which chunk is best, and its three rules
5. What an **embedding** is and how **meaning search** finds things keyword search misses
6. How to **measure** a search system (Recall@k, MRR) instead of saying "it seems to work"
7. How **RAG with citations** makes answers checkable

New words? Every one of them is in the **[glossary](../glossary.md)**.

## What this week is NOT

- ❌ Training or fine-tuning any model (we *use* models this week)
- ❌ Running students' code (that's Week 2)
- ❌ Agents (Week 2), hints or a web app (Weeks 3–4)
- ❌ Using LangChain/LlamaIndex. We build every piece ourselves, so you understand what those libraries do inside.

---

## Suggested pace (7 days, ~2–3 hours/day)

| Day | Read / watch | Build |
|---|---|---|
| **Day 0** | – | [Setup](../setup/setup_guide.md) (do it before Day 1!) |
| **Day 1** | [LLM basics](resources/llm_basics.md) + one video | [Task 0: your first LLM call](tasks/task0_first_llm_call.md) |
| **Day 2** | [Retrieval 101](resources/retrieval_101.md), Parts 1–2 | [Task 1: build the corpus](tasks/task1_corpus_and_chunking.md) |
| **Day 3** | Retrieval 101, Part 3 | [Task 2: BM25 from scratch](tasks/task2_bm25.md) |
| **Day 4** | Retrieval 101, Part 4 | [Task 3: meaning search with embeddings](tasks/task3_embeddings.md) |
| **Day 5** | Retrieval 101, Part 5 | [Task 4: write test questions + measure](tasks/task4_benchmark_and_eval.md) |
| **Day 6** | – | [Task 5: RAG with citations](tasks/task5_rag_with_citations.md) |
| **Day 7** | – | Finish Level 3 parts, write your [report](report_template.md), mentor check-in |

Fall behind? That's fine: finish **Levels 1–2** of every task first, then come back for Level 3.

---

## Resources

> **How to use these:** 🟢 if a topic is new to you, start there. 🟡 is for everyone. 🔴 is optional, for when you want the full picture. **Don't try to read everything.** Pick what you need.

### Our own notes (written for this course, read these first)
- 🟢 **[LLM basics](resources/llm_basics.md)**: tokens, next-token prediction, context windows, hallucination, why RAG helps. No math.
- 🟢 **[Retrieval 101](resources/retrieval_101.md)**: chunking, BM25 worked out by hand on a tiny example, embeddings, cosine similarity, Recall@k and MRR.

### 1. LLMs: what they are
- 🟢 📺 [3Blue1Brown: Large Language Models explained briefly](https://www.youtube.com/watch?v=LPZh9BOjkQs) (8 min). The best short visual intro.
- 🟡 📺 [Andrej Karpathy: Intro to Large Language Models](https://www.youtube.com/watch?v=zjkBMFhNj_g) (1 hr). Watch at least the first 20 minutes.
- 🔴 📺 [3Blue1Brown: Transformers, the tech behind LLMs](https://www.youtube.com/watch?v=wjZofJX0v4M) (27 min). How the model works inside.
- 🔴 📺 [Andrej Karpathy: Let's build the GPT Tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE) (2 hr). Everything about tokens, built from scratch.

### 2. Python skills you'll need this week
- 🟢 [The Python Tutorial](https://docs.python.org/3/tutorial/): sections 3–5 (lists, dicts, functions) and 9 (classes), if you're rusty.
- 🟢 [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html): arrays, `@`, `argsort`. We use NumPy in Tasks 2–3.
- 🟢 [Python `re` (regex) HOWTO](https://docs.python.org/3/howto/regex.html): only the first few sections; used in Tasks 2 and 5.

### 3. Keyword search and BM25
- 🟡 [Elastic: Practical BM25, Part 2: The BM25 algorithm and its variables](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables). The clearest explanation of what k1 and b do.
- 🟡 [Stanford IR book, Chapter 6: Scoring and term weighting](https://nlp.stanford.edu/IR-book/html/htmledition/scoring-term-weighting-and-the-vector-space-model-1.html). Read 6.2 (tf-idf); skim the rest.
- 🔴 [Stanford IR book, §11.4.3: Okapi BM25](https://nlp.stanford.edu/IR-book/html/htmledition/okapi-bm25-a-non-binary-model-1.html). Where the formula comes from.

### 4. Embeddings and meaning search
- 🟢 [Jay Alammar: The Illustrated Word2vec](https://jalammar.github.io/illustrated-word2vec/). The best picture-based intro to "words as lists of numbers".
- 🟡 [Sentence Transformers: Quickstart](https://sbert.net/docs/quickstart.html). The library we use in Task 3.
- 🔴 [Vicki Boykis: What are embeddings?](https://vickiboykis.com/what_are_embeddings/). A free, thorough book-length guide.
- 🔴 [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard). How people compare embedding models (for Task 3 Level 3).

### 5. RAG and measuring it
- 🟡 [Anthropic: Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval). A real-world write-up that combines BM25, embeddings and reranking, with measured results. It's exactly the direction this project takes, and a preview of Week 3.
- 🟡 [Weaviate: Retrieval evaluation metrics](https://weaviate.io/blog/retrieval-evaluation-metrics). Recall@k, MRR and nDCG with pictures.
- 🔴 [Stanford IR book, Chapter 8: Evaluation in IR](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-in-information-retrieval-1.html). The classic treatment.
- 🔴 [Hamel Husain: Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/). Why serious AI teams build tests first.
- 🔴 [Lewis et al. (2020): Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). The paper that named RAG. Read the abstract and look at Figure 1.

---

## Tasks

This week's work is building, not answering questions. Each task builds one piece of the knowledge base, and each one goes **Level 1 (basics) → Level 2 (core) → Level 3 (advanced)**.

| Task | You build | Code you fill in |
|---|---|---|
| [**Task 0**](tasks/task0_first_llm_call.md): First LLM call | Talk to an LLM from Python, catch it hallucinating | `tutor/llm.py` |
| [**Task 1**](tasks/task1_corpus_and_chunking.md): Corpus + chunking | Turn 164 articles into ~1,100 well-cut chunks | `tutor/retrieval/chunker.py` |
| [**Task 2**](tasks/task2_bm25.md): BM25 from scratch | Keyword search, no libraries | `tutor/retrieval/bm25.py` |
| [**Task 3**](tasks/task3_embeddings.md): Embeddings | Meaning search (+ hybrid at Level 3) | `tutor/retrieval/dense.py` |
| [**Task 4**](tasks/task4_benchmark_and_eval.md): Benchmark + evaluation | 10 test questions, then measure BM25 vs embeddings | `tutor/eval/retrieval_metrics.py` + `benchmark/` |
| [**Task 5**](tasks/task5_rag_with_citations.md): RAG with citations | Grounded answers + citation checking; plain LLM vs RAG | `tutor/rag.py` |

**Check your code any time:**

```bash
pytest tests/week1              # everything
pytest tests/week1 -k task2     # one task
pytest tests/week1 -k level1    # only Level 1 tests
```

At the start, every test fails with `NotImplementedError`. That's expected: each one turns green as you finish a TODO.

---

## Done when

**Everyone (Levels 1–2):**
- [ ] `python setup/verify_setup.py --llm` passes
- [ ] All Level 1 and Level 2 tests pass: `pytest tests/week1 -k "level1 or level2"`
- [ ] `python scripts/build_corpus.py` builds your corpus
- [ ] Your 10 benchmark questions pass `python benchmark/validate.py` and are submitted as a pull request
- [ ] You have a results table: BM25 vs embeddings (Recall@1/3/5/10)
- [ ] `outputs/baseline_vs_rag.md` exists and you've filled in your verdicts
- [ ] `reports/week1.md` is written ([template](report_template.md))

**Advanced track (Level 3), aim for as many as you can:**
- [ ] All tests pass: `pytest tests/week1`
- [ ] Chunking experiment: fixed-size vs heading-based, measured
- [ ] BM25 tuning experiment (k1, b), measured
- [ ] Hybrid search (RRF) measured against BM25 and embeddings
- [ ] MRR in your table + failure analysis grouped into categories
- [ ] "Not in my notes" test: questions the corpus can't answer

## What to submit

1. **Pull request** to the main repo with **only** your file `benchmark/concept_set/<your-github-username>.jsonl` (see [Task 4](tasks/task4_benchmark_and_eval.md)).
2. **The link to your fork**, with your code and `reports/week1.md` pushed, sent to your mentor.

## 💬 Mentor check-in (10 minutes, end of week)

Be ready to talk about:
- One question where **BM25 beat embeddings**, one where **embeddings beat BM25**, and *why*.
- One time the plain LLM was wrong (or vague) and RAG fixed it, or didn't.
- What still feels fuzzy?

## Common issues

**"Every test fails with NotImplementedError."** Expected at the start. Fill in the TODOs.

**"`FileNotFoundError: data/corpus.jsonl`."** Run `python scripts/fetch_corpus.py` then `python scripts/build_corpus.py`.

**"Embedding the corpus takes forever."** The first run embeds ~1,100 chunks, which takes a few minutes on a laptop CPU. After Task 3 Level 3 (caching) it's instant.

**"Rate limit errors."** Free tiers are limited per minute. Do the retry bonus in Task 0, and run the baseline comparison on your 10 questions only.

**"I want to do more."** Do every Level 3 item, then try the ⭐ ideas at the end of each task.

## Looking ahead

In **Week 2** the tutor gets hands: it will **run code**. You'll build a safe sandbox and a *stress tester* that automatically finds the smallest input where a student's solution gives the wrong answer. "Your code fails on `[3, 1, 3]`" beats "check your edge cases" every time.

---

**Start here → [LLM basics](resources/llm_basics.md), then [Task 0](tasks/task0_first_llm_call.md).**
