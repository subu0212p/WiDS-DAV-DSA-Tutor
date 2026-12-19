# Week 1 Report: Subodh Patel (subu0212p)

## Setup
- **LLM provider and model:** Groq, `openai/gpt-oss-120b`. The default `llama-3.3-70b-versatile` returned 404 on my account, so I picked a model from my Groq model list. Because gpt-oss is a reasoning model, its "thinking" used up the default `max_tokens=800` (empty or cut-off replies), so I raised the default in `chat()` to 2000.
- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions, CPU).
- **Levels completed:** T0: 1-2 (+ L3 retries) · T1: 1-2-3 (+ noise-heading fix) · T2: 1-2 · T3: 1-2 (+ L3 caching and RRF) · T4: 1-2 (+ L3 MRR, chunking and hybrid experiments) · T5: 1-2 (+ L3 "not in my notes" test). All 40 tests pass (`pytest tests/week1`).
- Environment notes: macOS's built-in Python was 3.9.6, so I installed 3.12. The first clone was inside a OneDrive folder and `fetch_corpus.py` failed (git timed out while OneDrive synced), so I moved the repo to `~/Projects`.
- **Acknowledgement:** I used an AI assistant (Claude) as a tutor this week, for setup help, explanations and code hints. All runs, numbers and outputs below are from my own machine.

## Task 0: First LLM call
- **Best hallucination caught:**
  - *Question:* "Can Dijkstra handle negative edge weights if there are no negative cycles?"
  - *LLM answer:* it said "No", but then tried to build a counter-example five times. Each attempt was broken, and it wrote things like "Wait, that's larger…" before the answer got cut off.
  - *Correct answer:* No. Counter-example: s→a (2), s→b (1), a→b (−2), b→c (1). Dijkstra finalizes b at 1 and c at 2, but the true distance to c is 1 (s→a→b→c).
  - *Why it went wrong:* the model "knows" the headline fact, but it generates the example token by token without actually running the algorithm, so it confidently produces wrong arithmetic.
- **Second one:** asked about the **sqrt tree**, it described sqrt decomposition plus a segment tree over blocks, with O(√n + log n) queries. The real Sqrt Tree (CP-Algorithms) answers queries in O(1) after O(n log log n) preprocessing. It mixed up a niche structure with a similar-sounding common one.
- It got these right: building a heap is O(n), and DSU with only path compression is O(log n) amortized, not α(n).
- **System prompt:** the "first-year tutor, max 5 sentences" prompt gave exactly 5 sentences (but skipped the example I asked for). The "pirate" prompt changed the tone completely and made the answer much longer, with tables and code. The system prompt controls style and length strongly, which is why Task 5 uses it to force source-only answers.
- *(Level 3)* Added retries with exponential backoff (5 s, 10 s, 20 s) to `chat()`. This paid off in Task 5, where 24 calls ran back to back on the free tier.

## Task 1: Corpus and chunking
164 articles.

| | fixed-size (1000 / 100) | heading-based | heading + size rules (main) |
|---|---|---|---|
| chunks | 1858 | 1048 | 1124 (1118 after noise fix) |
| min / median / max size | 108 / 1000 / 1000 | 31 / 966 / 15775 | 62 / 1193 / 7061 |

(Sizes are from the build before the noise fix below; it removed 6 chunks. The 7061-character max is one code block that can't be split without breaking it.)

- **Badly cut fixed-size chunks:**
  - `graph/dijkstra.md#f7` / `#f8`: #f7 starts mid-word ("arch requires $O(n)$ operations…", the end of "search") and ends in the middle of the C++ main loop, so `if (d[v] == INF) break;` is split across #f7 and #f8. Neither chunk is a complete, readable implementation, so a question like "dijkstra code" gets half a function.
  - `graph/dijkstra.md#f11`–`#f14` are nothing but Practice Problems links (Codeforces/UVA/SPOJ URLs). They're pure noise that matches any query mentioning "problem".
- **Design decision / bug fix:** the noise filter compared headings exactly, so these slipped through: `## Practise Problems` (knapsack, British spelling), `Practice problems:` with a trailing colon (7 articles), `Related problems in online judges`, and `References, bibliography and other sources`. Link-list chunks were then showing up as top BM25 results. I changed `is_noise_heading` to normalize the heading (lowercase, strip a trailing `:`, map "practise" → "practice") and added the two extra headings. This removed 6 link-list chunks (1124 → 1118). Min 300 / max 2500 were kept as given. Merging fixed the 1-line "Introduction" chunks (132 → 16 chunks under 300 characters), and splitting cut the over-2500 chunks from 152 to 16.

## Task 2: BM25
- **Worked example** (D1–D3 from Retrieval 101, query "negative weights"): D2 says "negative" twice but doesn't get double the score; tf saturates (rule 2) and D2 is longer than average (rule 3).
- **Worked:** "fenwick tree prefix sum": all top 5 are `fenwick.md` (top score 16.9). The exact rare words "fenwick" and "prefix" match.
- **Failed:** "how do I order tasks so each comes after the ones it depends on": the top results were suffix-array LCP (it matched "task"), intersecting segments, point location, parallel binary search and cut points. Topological sort wasn't there, because that article never says "order", "tasks" or "depends".
- **Failed:** "can I paint a graph with two colours": #1–#3 were *"Paint the edges of the tree"* (literal "paint" match, wrong topic), and bipartite check only came #4. Also "colours" (British) ≠ "colored".
- BM25 matches **words**, not **meaning**: great when the student uses the article's vocabulary, bad otherwise.

## Task 3: Embeddings
| query | BM25 good? | embeddings good? | hybrid |
|---|---|---|---|
| fenwick tree prefix sum | ✅ all top 5 fenwick | ✅ all top 5 fenwick (cos 0.65) | – |
| order tasks … depends on | ❌ random "task" matches | ❌ job **scheduling** articles (close meaning, wrong topic) | – |
| paint a graph with two colours | ⚠️ bipartite #4 | ❌ tree painting, DFS, cycle finding; bipartite not in top 5 | ✅ bipartite #2 and #3 |

- **When each wins:** BM25 wins when the question contains rare, exact terms (algorithm names, "fenwick"). Embeddings win when the student paraphrases, but a small model can still latch onto surface words ("paint", "colour"), and it can land on a topic that is *related* but wrong (scheduling vs. topological order). Hybrid helped here because the right chunk was mid-ranked in both lists.
- *(Level 3)* Caching: the first run embeds 1118 chunks in 18 batches (a few seconds on my laptop after the model download). Later runs load `data/embeddings/*.npy` instantly. I didn't try the bge model.

## Task 4: Benchmark and evaluation
My 10 questions (5 topics, 3 easy / 4 medium / 3 hard, most describe the problem without naming the algorithm) pass `validate.py` and are submitted as [PR #6](https://github.com/ummehani113/WiDS-DAV-DSA-Tutor/pull/6).

**All questions (20 = mentors' 10 + mine), main corpus:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.30 | 0.71 | 0.72 | 0.80 | 0.62 |
| dense | 0.51 | 0.67 | 0.77 | 0.88 | 0.75 |
| hybrid | 0.41 | 0.61 | 0.78 | 0.84 | 0.69 |

**My 10 questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.23 | 0.80 | 0.80 | 0.82 | 0.60 |
| dense | 0.53 | 0.70 | 0.82 | 1.00 | 0.77 |
| hybrid | 0.33 | 0.65 | 0.80 | 0.82 | 0.65 |

**5 failures analyzed:**
1. **mentors-06 (topological sort):** vocabulary mismatch. "Order tasks / depends on" shares no words with the article. BM25 returned unrelated chunks, and dense returned job-scheduling articles (similar meaning, wrong topic).
2. **mentors-08 (MST, "cheapest way to build roads"):** "cheapest", "cities" and "roads" pulled in `convex_hull_trick.md` and `manhattan-distance.md`. Only Prim showed up, while Kruskal was missed. Generic optimisation words beat the concept.
3. **subu0212p-09 (SCC):** both retrievers returned `search-for-connected-components.md`, the *undirected* version. It's a similar-but-wrong topic, because "groups where every node can reach every other" sounds like plain connected components.
4. **subu0212p-03 (primes up to 10⁷):** the sieve article is found (rank 3), but `phi-function`, `garners-algorithm` and `factorization` rank above it because "prime" appears everywhere in the algebra folder. The linear-sieve gold doc never appears, so recall is only 0.5.
5. **subu0212p-04 (LCA):** every retrieved doc is an LCA article, but I listed **4** gold docs and the top 5 never contains all four. This is partly a **labelling** issue: too many gold docs makes recall look worse than search really is.

Also: **mentors-02 (DSU)** was found by both BM25 and dense, but **hybrid missed it** (bipartite-check and geometry chunks got fused into the top 5). RRF can hurt when one list puts junk high.

**(Level 3) Chunking experiment, fixed-size corpus (1858 chunks), 20 questions:**

| retriever | recall@1 | recall@3 | recall@5 | recall@10 | mrr |
|---|---|---|---|---|---|
| bm25 | 0.48 | 0.58 | 0.68 | 0.74 | 0.73 |
| dense | 0.55 | 0.66 | 0.81 | 0.93 | 0.83 |

Surprise: fixed-size chunks were **not** worse for dense here (R@5 0.81 vs 0.77), and BM25 R@5 dropped only slightly (0.72 → 0.68). With 20 questions, one question is worth 0.05, so most of these differences are within noise. I wouldn't conclude fixed-size is better without many more questions. Heading chunks still give much more readable sources for Task 5.

**Failure categories (dense, main corpus):** vocabulary/paraphrase mismatch (topo sort, MST), similar-but-wrong topic (SCC vs. connected components, scheduling), generic word dominates (primes), and gold-label issues (LCA with 4 docs, mentors-01 needing both Dijkstra and Bellman-Ford).

**Recommendation:** use **dense** as the default retriever. It has the best MRR (0.75) and the best recall@1, so the right chunk is usually on top, which matters most for RAG with k = 5. Hybrid is worth revisiting with a better fusion or a reranker (Week 3), since it fixed "paint two colours" but broke the DSU question.

## Task 5: RAG with citations
- **Summary line** (dense retriever, my 10 questions + 2 unanswerable): *12 questions. RAG answers with at least one citation: 7/12. Answers citing a source that doesn't exist: 0/12. Answers saying 'not in my notes': 3/12.*
- **Citation-check bug I found:** two answers (subu0212p-01 binary exponentiation, subu0212p-06 0-1 BFS) *did* cite sources, but gpt-oss wrote them as `【S1】` / `【S4】` (full-width brackets), which my regex doesn't match. So the real citation rate is **9/10** on answerable questions, not 7/12. The checker should accept that bracket style too.
- **RAG clearly better: subu0212p-07 (sparse table).** RAG gave a 3-sentence answer citing `sparse-table.md` and `rmq.md`: O(N log N) build, O(1) query from two overlapping intervals, and only valid because the array is static. The plain LLM was correct but ran to ~150 lines with several alternatives. For a beginner, the short sourced answer is better and checkable. Same pattern for the min-stack, Manacher and divide-and-conquer DP questions.
- **Plain LLM better: subu0212p-09 (SCC).** RAG said "I couldn't find this in my notes", because retrieval never brought the SCC article into the top 5 (it got connected components, topological sort, BFS…). The plain LLM correctly explained SCCs with Kosaraju and Tarjan. **RAG is only as good as retrieval.** Following the rules, it refused instead of guessing, which is the safe behaviour but unhelpful here.
- **RAG partly failed: subu0212p-03 (primes).** It answered correctly with the sieve [S3], but it couldn't mention the linear sieve because that article wasn't retrieved. 4 of 5 sources were irrelevant (Garner, factorization, phi).
- **Faithfulness note:** in `ask.py "why does dijkstra fail with negative edges?" --retriever dense`, the two middle sentences have **no citation**. They're the model's own reasoning. They happen to be correct, but they aren't backed by a source.
- *(Level 3)* **Refusal test:** "How do I center a div in CSS?" and "Explain the Raft consensus algorithm" were both answered with "I couldn't find this in my notes." (**2/2 correct refusals**). The plain LLM happily answered both at length. Over all 12 questions there was 1 wrong refusal (SCC, caused by retrieval).

>  **My verdicts (per question, from `outputs/baseline_vs_rag.md`):** 01 RAG (short, correct, cited), 02 RAG, 03 tie (both right, RAG missed linear sieve), 04 RAG, 05 RAG, 06 RAG, 07 RAG, 08 RAG, 09 **plain** (RAG wrongly refused), 10 RAG (plain also correct but long; its Knuth-optimisation section is extra and not needed). 

## Reflection
- **Most surprising:** the plain LLM is often *correct*. Its problem is that it's long, unsourced, and confidently wrong on niche topics (sqrt tree) or when it improvises examples (Dijkstra). And RAG's biggest failure wasn't the LLM at all: it was retrieval (SCC refused, primes half-answered).
- **Still fuzzy:** why fixed-size chunks scored about the same as heading chunks for dense search, and whether that's real or just noise with 20 questions.
- **Questions for my mentor:**
  1. With only ~20–100 questions, how do we decide if a 0.03 difference in Recall@5 is real (bootstrap?), and how many questions would we need?
  2. Should gold docs list *every* related article (like 4 LCA articles), or only the best one or two? It changes recall a lot.
  3. Would a reranker, or asking the LLM to rewrite the question first ("order tasks" → "topological sort"), fix the vocabulary-mismatch failures better than hybrid search?
