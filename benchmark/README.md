# Our Benchmark 🎯

A **benchmark** is a fixed set of test questions with known correct answers. Every version of the tutor gets measured on the same questions, so we can say "hybrid search is better than BM25" with numbers, not feelings.

**Everyone contributes.** This is how a research team builds an evaluation set, and it's part of your grade.

| Set | What it tests | Added in |
|---|---|---|
| `concept_set/` | Concept questions: does search find the right article? Is the answer correct? | Week 1 |
| `bug_set/` | Buggy (and some correct) solutions with a known bug: does the tutor find it, with a real counterexample? | Week 2 |

## Concept set: question format

One file per student: `concept_set/<your-github-username>.jsonl`. **One JSON object per line** (that's what `.jsonl` means), with no commas between lines.

| Field | Required | What to write |
|---|---|---|
| `id` | ✅ | `<username>-01`, `<username>-02`, ... (unique) |
| `author` | ✅ | your GitHub username |
| `question` | ✅ | a real student-style doubt, **in your own words** |
| `topic` | ✅ | e.g. `graphs`, `dynamic programming`, `strings`, `data structures`, `searching`, `math` |
| `difficulty` | ✅ | `easy`, `medium` or `hard` |
| `gold_docs` | ✅ | list of article paths that answer it, e.g. `["graph/dijkstra.md"]` (the path under `data/raw/cp-algorithms/src/`) |
| `reference_answer` | ✅ | a correct 1–3 sentence answer, in your own words |
| `gold_section` | optional | the section heading that holds the answer (for Level 3 section-level evaluation) |

Example (from `mentors.jsonl`):

```json
{"id": "mentors-06", "author": "mentors", "question": "How do I order a list of tasks so that every task comes after all the tasks it depends on?", "topic": "graphs", "difficulty": "easy", "gold_docs": ["graph/topological-sort.md"], "reference_answer": "Model tasks as a directed graph and compute a topological order, e.g. with DFS: add each vertex to a list after visiting all its descendants, then reverse the list. It only exists if the graph has no cycle."}
```

## Rules

1. **Your own words.** No copying sentences from CP-Algorithms. The validator flags any 8 words in a row that also appear in the corpus.
2. **Realistic.** Write what a confused student would actually type, not a textbook sentence.
3. **Varied.** At least 3 topics; at least 2 easy, 2 medium and 2 hard; at least 3 questions that describe the problem without naming the algorithm.
4. **Checked.** Open each gold article and confirm it really answers the question. Wrong labels make *everyone's* numbers wrong.
5. **Not in the knowledge base.** Benchmark questions must never be added to the corpus. If they were, we'd be testing the bot on its own textbook.

## Check and submit

```bash
python benchmark/validate.py concept_set/<your-github-username>.jsonl
```

Fix every `ERROR`, then open a **pull request** to the main course repo containing **only** your `.jsonl` file. A mentor reviews it, and once it's merged everyone's evaluation includes your questions.

> **How to open a pull request:** push the file to your fork, open your fork on GitHub, and click **Contribute → Open pull request**. GitHub's guide: [Creating a pull request from a fork](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request-from-a-fork).

---

## Bug set (Week 2)

One file per student: `bug_set/<your-github-username>.jsonl` with **4 entries** (3 logic bugs of different kinds and 1 correct program), plus up to 2 optional ones (1 with a syntax error and a logic bug, 1 slow program). C++ entries are welcome. Every entry is a program for one of the problems in [`problems/`](../problems/README.md). The full format and rules are in **[Week 2, Task 2](../week2/tasks/task2_bug_set.md)**; `bug_set/mentors.jsonl` has 15 complete examples (show one nicely with `python scripts/show_entry.py mentors-01`).

### Rules

1. **Realistic bugs.** Change 1 to 3 lines, the way a real student would get it wrong. An entry tagged "fails a hidden test" must pass the samples.
2. **Correct code too**, so we can measure false alarms.
3. **Checked by running.** The checker runs every entry against the correct solution and refuses bugs that are not real.
4. **Not in the tutor's prompts.** Never paste bug-set code into a prompt or the notes. That would be testing the tutor on its own answer key.

### Add, check and submit

```bash
python scripts/add_entry.py --help                                   # adds one entry, checking it first
python benchmark/validate_code_sets.py bug_set/<your-github-username>.jsonl
```

The checker runs the code, so it takes a minute or two. Then open **one** pull request containing **only** your file.

The midterm's extra measuring sets live in `midterm/measure/`, and the midterm's extra problems in `midterm/problems/`.
