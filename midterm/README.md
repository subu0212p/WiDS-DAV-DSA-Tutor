# Midterm: one tutor, doubts it has never seen

**Covers:** Weeks 1 and 2. **Individual work.** **Marks:** 40.
**Released:** end of Day 13. **Hidden doubts released:** Day 14. **Due:** end of Day 16.
**Submit:** push everything to your public fork (tables go in `reports/tables/`; see [How to submit](../week2/README.md#how-to-submit)), then fill in the response form. The form has a **required** column for your midterm report: paste the link to `reports/midterm.md` in your repository there.

**Watch first if Week 1 feels far away (short video):** [What is Retrieval-Augmented Generation (RAG)?](https://www.youtube.com/watch?v=T-D1OfcDW1M) by IBM Technology. A quick reminder of the Week 1 half of your tutor: search first, then answer from what was found.

*What to notice:* the video's point that a good system says "I don't know" when the search finds nothing useful. In your tutor that is the NOT_FOUND reply. It also shows that the answer can only be as good as what the search returns, which is why improvement A (the notes query) is on the menu. Her prompt has three parts (instruction, found text, question), the same as the prompt in `tutor/rag.py`.

## What you will show

1. You can join Week 1 (search the notes, answer with sources) and Week 2 (tools, agent, evidence-based reply) into **one tutor**.
2. Optional: you can make **one improvement** and measure it honestly, before and after.
3. Your tutor works on **doubts it has never seen**, and you can say where it fails.

## The four parts

| Part | What you do | Marks | How it is marked |
|---|---|---|---|
| 1. One tutor | Write `route`, `guess_language` and `answer` in `tutor/main.py` | 15 | The 8 tests in `tests/midterm/test_part1_tutor.py`, in proportion |
| 2. One improvement (**optional**) | Pick one option below, change the code, measure before and after | no marks | Do it if you have time; it is the best practice for Week 3 |
| 3. Hidden doubts | Run your tutor on the 10 hidden doubts released on Day 14 | 15 | 7.5: all 10 run and the table is pushed. 7.5 × (bugs found ÷ bugs present) |
| 4. Report | `reports/midterm.md`, about 1 page, in your own words | 10 | 2.5 for each of the 4 headings with real content |

**Mentor check-in (required, not marked):** 5 minutes in which you explain your tutor (and your improvement, if you did Part 2) to your mentor. It confirms that the work is yours.

**Help policy:** the same as the weekly tasks. AI may help you understand ideas and errors. The graded code is written by you. The report is typed by you. A report section that reads as AI-written gets 0.

---

## 1. The whole tutor in one picture

```
                       a doubt (+ maybe code)
                                │
                        route(doubt, code)
                 ┌──────────────┴──────────────┐
           no code: "concept"              code: "code"
                 │                              │
     Week 1: search CP-Algorithms     Week 2: syntax gate -> agent with tools
     and patterns/, answer with       (samples, stress test, speed check, notes)
     sources [S1], [S2]               -> evidence-based reply, logic first
                 └──────────────┬──────────────┘
                          one reply
```

Two real runs of the finished tutor (no-model mode, so the replies are built without Ollama):

```
$ python scripts/ask_tutor.py --doubt "Why does Dijkstra fail with negative edges?" --no-model
(route: concept)

I can't write an explanation without a language model, but these notes answer your question:
- D´Esopo-Pape algorithm > Introduction
- Hungarian algorithm for solving the assignment problem > Connection to the Successive Shortest Path Algorithm
- Dijkstra Algorithm > Introduction
```

```
$ python scripts/ask_tutor.py --doubt "Max product of two numbers: I sort and multiply the last two. Wrong answer on test 4. Why?" \
      --file mine.py --problem max-pair-product --no-model
(route: code)

I could not find a problem: Your code passes all the sample tests. At the biggest input (n = 200000)
your code would take about 0.047 seconds; the limit is 2. That is evidence, not proof.
```

Both replies are honest, and both are weak. The first lists one good note out of three. The second misses a real bug (two big negative numbers give a bigger product): `max-pair-product` is a new problem with no `brute.py`, so the stress test could not run. Finding weaknesses like these, and fixing one, is what the midterm is about. In your report, trace one doubt through your own tutor the same way.

---

## 2. Building the one tutor (Part 1)

Almost everything already exists:

| Piece | Where it is | From |
|---|---|---|
| Search and answer with sources | `tutor/rag.py` `answer_with_rag` | Week 1 |
| Notes search over CP-Algorithms and `patterns/` | `tutor/tools/registry.py` `notes_search` | Week 2, Task 5 |
| The code pipeline | `tutor/agent.py` `solve_doubt` | Week 2, Task 5 |
| Wiring them to the real model and corpus | `tutor/main.py` `real_pieces` (given) | |

You write three short functions in `tutor/main.py` (the docstrings give every step): `route` (about 1 line), `guess_language` (about 1 line) and `answer` (about 12 lines). Every outside piece is passed in, so the tests use fakes and need no model.

```bash
pytest tests/midterm/test_part1_tutor.py -v
python scripts/ask_tutor.py --doubt "What is a monotonic stack?" --no-model
python scripts/ask_tutor.py --doubt "Fails test 3" --file mine.cpp --problem next-greater
```

---

## 3. Choosing your improvement (Part 2, optional)

This part carries no marks. If you have time, pick **one**. Each comes with its own small measuring set in `midterm/measure/` and one command that measures it. The "today" numbers below are real runs of the mentors' Week 2 solution.

| Option | What is weak today | Measured by | Today | Needs Ollama? | Reread |
|---|---|---|---|---|---|
| **A. Better notes query** | The query is often only the problem's title. `mentors-03` gets no useful note; `mentors-10` and `mentors-12` miss too. | right note in the top 2, on 15 mentor entries | 12 of 15 | no | Task 5 notes, section 7 |
| **B. Stronger leak check** | "Would long long help here?" passes `question_is_safe`, and the safe "What happens when k = 0?" is blocked. | 30 questions marked leak or safe | catches 10 of 15 leaks, blocks 2 of 15 safe | no | Task 5 notes, section 8 |
| **C. Problems outside our pool** | With no `brute.py`, the stress test cannot run, so hidden-test bugs are missed. | found, on 5 new problems with no brute force | 0 of 5 (no model) | **yes** | Task 3 notes, section 6 |
| **D. LeetCode format** | `class Solution` code prints nothing when run, so the tutor "finds" a bug on every sample, and none of them is real. | found, on 5 LeetCode entries | 0 of 5, and 5 claims it could not show | no | Task 3 notes, section 7 |

Some hints, without the answers:
- **A:** look at which `evidence_query` rules never fire for the misses. What does the failing input or the doubt type tell you? Can the doubt type pick a pattern note directly?
- **B:** collect the leaks your check misses and the safe questions it blocks. What do they have in common? A rule that catches one leak but blocks five safe questions is not an improvement.
- **C:** the given `llm_write_brute` and `accept_brute` exist (Task 3). Why does the agent's stress test not use them, or why do they fail? Better prompt, more tries, a different check?
- **D:** `wrap_leetcode` exists (Task 3). Where in the pipeline should LeetCode code be turned into a normal program, so that every tool sees the same program? Then: are the inputs and the reply shown in LeetCode's format?

D is the smallest change; A and B take the most thinking about what "better" means; C depends most on your model. All four can earn full marks.

---

## 4. Measuring before and after, fairly

```bash
python scripts/midterm_measure.py --option notes --label before      # BEFORE you change anything
# ... make your change ...
python scripts/midterm_measure.py --option notes --label after
python scripts/midterm_measure.py --option notes --compare           # writes reports/tables/midterm_notes_compare.md
```

Rules for an honest comparison:
- **Measure "before" first**, on the same entries and with the same model as "after". Changing two things at once (your code and the model) means you can't tell which one helped.
- **Write "k of n"**, never only a percent. 13 of 15 against 12 of 15 is one entry: say so.
- **Check you broke nothing:** `pytest tests/week2 -v` must still pass.
- **A worse result is a result.** If "after" is worse, push it anyway and explain it in your report. Honest measurement of a failed idea is worth as much as a success; a "better" table that was not measured fairly is worth nothing.

Push `reports/tables/midterm_<option>_before.md`, `..._after.md` and `..._compare.md`.

---

## 5. The hidden doubts (Part 3) and the report (Part 4)

**Hidden doubts.** On Day 14 the mentors publish `midterm/hidden/hidden_doubts.jsonl`: 10 doubts written in the style of the student SOPs, including C++ code, all 7 doubt types and some correct code. Pull, then:

```bash
python scripts/eval_bugs.py --mode agent --file midterm/hidden/hidden_doubts.jsonl
# no model on your laptop: use --mode tools instead (graded the same way)
```

Push `reports/tables/bug_eval_agent_hidden_doubts.md` (or the tools one). Don't change your code after seeing the hidden doubts just to pass them: the check-in will ask about it.

**The report.** Copy `midterm/report_template.md` to `reports/midterm.md`. Four headings, about a page in total, in your own words. Mentioning that AI helped you understand something is fine; letting it write the report is not.

1. **How my tutor answered one doubt.** Pick one doubt (a hidden one is best). What did it run, in which order, and what did it reply? Paste the reply.
2. **My improvement and its numbers.** What you changed, why, and the before and after numbers. Skipped Part 2? Write instead: one weakness you saw in your tutor, and what you would change.
3. **One failure I could not fix.** An entry your tutor gets wrong, and what you think the reason is.
4. **What I would try next.** One idea, and how you would measure it.

An example of the right length and tone for one section (about a different improvement, so it can't be copied):

> *I changed the speed check to try one more size before giving up. Before: 2 of 3 slow entries were called "too slow". After: 3 of 3. The third one only became slow at n = 4096, which my old size plan never reached. It costs about 4 more seconds per doubt.*
