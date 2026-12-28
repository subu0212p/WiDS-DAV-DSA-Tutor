# Building the tutor's brain

Tasks 1 to 4 gave the tutor hands: it can run code safely, find a failing input, and time code. This week's last building task gives it a brain that decides **which tool to use for which doubt**, and then writes a reply that teaches instead of handing over the answer.

**Watch first (short video):** [What are AI Agents?](https://www.youtube.com/watch?v=F8NKVhkZZWI) by IBM Technology. It explains, with drawings, how a language model can reason, call tools and read their results, which is the loop you build here.

*What to notice:* the three stages it describes: a model alone, then a system where a fixed program decides the steps (his vacation-days example is exactly the Week 1 search-then-answer tutor), then a system where the model decides the steps. This week the model decides which tool to call, using the reason, act, observe loop (ReAct). He also says that for a narrow, well-defined problem a fixed program is often better than a free agent. That is why our tutor sits in between on his "sliding scale": the model chooses, but our code checks every step, stops after 6 steps, and has a fixed fallback plan. His third part, memory, comes in Week 4.

The brain is a small local model (Ollama). Small models are good at choosing and bad at facts. So the whole design follows one rule:

> **The model chooses the tools and writes one question. Every fact in the reply comes from a tool.**

Read the sections in order. Each one matches a function you write or a piece that is given.

---

## 1. The picture: one doubt from start to end

The doubt is `mentors-01` from the mentor bug set:

> "My Kadane solution passes both samples but fails a hidden test. What case am I missing?"

```
 doubt + code
      │
      ▼
 syntax gate (given) ──── code does not compile? ──► repair ONLY the broken lines, check it (Task 1)
      │
      ▼
 agent loop (you write run_agent)
      model: "run_samples"      ──►  tool result: Sample 1 PASS, Sample 2 PASS
      model: "stress_test"      ──►  tool result: input "1 1", expected 2, printed 1
      model: "finish", found_bug true, + one guiding question
      │
      ▼
 notes search with a query built from the evidence (you write evidence_query)
      │
      ▼
 reply (you write compose_reply): logic first, then syntax, then what to read
```

This is the real conversation. The model replies were **scripted by us**, because Ollama does not run on the machine where these notes were written. The tool results are **real output** of the tools from Tasks 3 and 5. When you run it with your own Ollama model, the model's words will differ; the tool results will be the same.

```
MODEL: {"thought": "The student says it passes the samples, but I should confirm that first.",
        "tool": "run_samples", "args": {}}
TOOL:  Result: Sample 1: PASS (verdict OK)
       Sample 2: PASS (verdict OK)
MODEL: {"thought": "Samples pass, so I need a hidden-test style input: stress test.",
        "tool": "stress_test", "args": {}}
TOOL:  Result: Stress test FOUND a failing input (random small inputs, after 42 tests, shrunk to size 2):
       Input:
       2
       1 1
       Expected output:
       2
       Your code printed:
       1
MODEL: {"thought": "The stress test found that 1 1 gives 1 instead of 2.", "tool": "finish",
        "args": {"found_bug": true, "question": "Trace your loop by hand on the array 1 1. Which
        numbers does it look at, and which subarray does best end up describing?"}}
```

And the reply the student gets (real output of `compose_reply`):

```
What I found:
On the input
2
1 1
the expected output is '2', but your code printed '1'.

A question to think about:
Trace your loop by hand on the array 1 1. Which numbers does it look at, and which subarray does best end up describing?

To read: Search the subarray with the maximum/minimum sum > Introduction; Search the subarray with the maximum/minimum sum > Problem statement
```

Notice what is **not** in the reply: no corrected code, no "change line 4". The student gets a fact they can check (`1 1` gives 1) and a question that points at the bug.

---

## 2. Why the model only chooses

A 4-billion-parameter model will happily say "your loop is off by one" about correct code. It cannot run code in its head. So we never let it state a fact:

| Job | Who does it | Why |
|---|---|---|
| Decide which tool to run next | the model | needs to understand the doubt's words |
| Run the code, find the failing input, time it | the tools (Tasks 1 to 4) | facts must be checked, not guessed |
| Decide "there is a bug" | the model, **only after a tool failed** (the evidence rule) | stops made-up bugs |
| Write the "What I found" part | your code, from the tool's summary | always true |
| Write the guiding question | the model, then checked by your code | the only creative part, and it is checked |
| Order the reply (logic, then syntax, then notes) | your code | the same every time |

**The evidence rule.** If the model says `"found_bug": true` but no tool result so far has `failed == True`, `run_agent` does not accept it. It sends back this message (word for word, it is `NO_EVIDENCE` in `tutor/agent.py`):

```
You said found_bug is true, but no tool result has shown the code failing or too slow yet. Run a tool
that can show it (stress_test, run_samples or speed_check), or finish with found_bug false.
```

For a doubt like `mentors-14` ("is my binary search really correct?"), the honest answer is "I could not find a problem", and the evidence rule is what makes the tutor say it.

---

## 3. The prompt, word for word

This is everything the model sees before the student's doubt. It is `SYSTEM_PROMPT` in `tutor/agent.py`, with the tool list filled in. Read it slowly. In Week 3 you will change it and measure what changes.

```
You are a patient tutor for data structures and algorithms. A student sends a
doubt and their code. You find EVIDENCE with tools; you never guess.

Tools:
- run_samples: Run the code on the problem's sample tests. Quick; a good first step. Arguments: {}
- stress_test: Compare the code with a slow, surely-correct solution on hundreds of small random inputs and some inputs with huge numbers. Finds the input for 'wrong answer on a hidden test', crashes and overflow. Takes up to about 30 seconds. Arguments: {}
- speed_check: Time the code at growing input sizes and predict the time at the biggest allowed input. Use it for 'Time Limit Exceeded' or 'too slow' doubts. Arguments: {}
- search_notes: Search the course notes for a concept, for example 'prefix sums' or 'memoization'. Arguments: {"query": "..."}
- finish: Stop. Arguments: {"found_bug": true or false, "question": "one guiding question for the student"}

Reply with ONE JSON object and nothing else:
{"thought": "<one sentence: what you do next and why>", "tool": "<tool name>", "args": {...}}

Rules:
- One tool per reply. After each tool you get its result, then you reply again.
- "found_bug": true ONLY if a tool result showed the code failing or too slow.
- The question must help the student find the problem themselves. No code, and do not say the fix.
- For "wrong answer", "fails a hidden test" or "crash": run_samples, then stress_test.
- For "too slow" or "Time Limit Exceeded": speed_check.
- Finish as soon as you have evidence, or when the tools found nothing wrong.

Example
Student: "My solution passes the samples but fails test 7."
You: {"thought": "The samples pass, so I need a hidden-test style input: stress test.", "tool": "stress_test", "args": {}}
Result: Stress test FOUND a failing input ... Input: 1 / -1  Expected output: -1  Your code printed: 0
You: {"thought": "There is evidence: the input -1 gives 0 instead of -1.", "tool": "finish", "args": {"found_bug": true, "question": "Trace your code by hand on the array -1. What is the value of best after the loop, and what should it be?"}}
```

Then comes the student's message (`USER_TEMPLATE`): the doubt, the problem statement, and the code **with line numbers**, so the model and the tools talk about the same lines.

Three things in this prompt matter most:
- **One worked example.** Small models copy examples far better than they follow rules. The example shows the exact JSON shape and a good question.
- **"One tool per reply."** The model never gets to plan five steps ahead and invent their results. It must wait for each real result.
- **Routing rules in plain words.** "Fails a hidden test" goes to the stress test, "too slow" to the speed check. These match the 7 doubt types from Task 2.

---

## 4. Reading the model's reply (`parse_action`)

You asked for one JSON object. Small models often send something like this instead:

```
Sure! Here is my next step:
```json
{"thought": "Check the samples first", "tool": "run_samples", "args": {}}
```
```

`parse_action` takes the text from the first `{` to the last `}` and reads it as JSON. If that is impossible, it returns a clear error, and `run_agent` sends it back once:

```
Your reply could not be read: Unknown tool 'stress'. Use one of: run_samples, stress_test, speed_check, search_notes, finish Reply with one JSON object only.
```

Clear errors matter: the model fixes its reply far more often when it is told exactly what was wrong.

Ollama can also force JSON output (the Core link below, "structured outputs"). Our code works without that, so it works with any model; trying it is a good Week 3 experiment.

---

## 5. The loop, the limit and the fallback (`run_agent`)

```
up to 6 model replies:
    reply = model(conversation)
    cannot read it?     -> send the error back once (one retry in total), else stop
    "finish"?           -> evidence rule, then done
    a tool?             -> run it, add "Result: ..." to the conversation
no proper finish?       -> FALLBACK: run the plain tool order, stop at the first failure
```

The **fallback plan** (given) chooses a fixed order from the doubt's words: doubts with "TLE", "slow" or "time limit" start with the speed check; everything else starts with the samples, then the stress test.

The fallback is also the **no-model mode**: `python scripts/agent.py --bug mentors-01 --no-model`. Everything still works, only the question comes from a template instead of the model. If your laptop cannot run Ollama comfortably, you can do the whole task in this mode and lose no marks.

Why a limit of 6? A confused model can call `run_samples` forever. Six replies is enough for samples, stress test, speed check, a notes search and a finish, with one spare.

---

## 6. Syntax first in the pipeline, logic first in the reply

Students often send code that does not even compile **and** has a logic bug (`mentors-09`, `mentors-10`). The order is:

1. **Before the agent** (`prepare_code`, given): Task 1's `check_syntax` finds the broken lines. The model is asked to repair **only those lines** (the prompt is `REPAIR_PROMPT`), and Task 1's `verify_repair` accepts the repair only if nothing else changed and it compiles. The tools test the repaired copy. The student's code is never changed.
2. **In the reply** (`compose_reply`, you write it): the **logic** issue comes first, because that is where the learning is. The syntax fixes come after, said directly, because there is nothing to discover in a missing colon.

If the repair fails (or there is no model), the tutor says honestly that it could not check the logic yet. Real no-model output for `mentors-09`:

```
I could not run your code until the syntax errors below are fixed, so I could not check the logic yet.

Syntax fixes (separate from the logic above):
- line 6: expected ':'
```

---

## 7. Searching the notes with the evidence (`evidence_query`)

Week 1's search works on words. A student's words are often a poor query. A real comparison on `mentors-02` (C++ prefix sums stored in `int`):

| Query | Top result |
|---|---|
| The student's words: "Prefix sums in C++. Accepted on small tests, wrong answer on a big test. My logic looks right, what is happening?" | Integer overflow > How to spot it, then **The edge cases hidden tests love** |
| Built from the evidence: "Range sum queries integer overflow long long" | **Integer overflow in C++ (int vs long long) > Common bugs**, then Sparse Table > Range Sum Queries |

The evidence query wins because the tool already knows **what** went wrong (the sanitizer said "signed integer overflow"). `evidence_query` turns tool results into search words: overflow, an index error, all-negative inputs, or the speed check's verdict.

**Why the `patterns/` notes.** CP-Algorithms explains algorithms beautifully, but it has almost nothing on the mistakes students make: overflow, sliding window traps, greedy that should be DP. In our tests, searching CP-Algorithms alone found nothing useful for those three. So the mentors wrote 10 short notes in `patterns/` (overflow, sliding window and two pointers, greedy vs DP, recursion and memoization, monotonic stack, binary search pitfalls, backtracking, linked lists and pointers, edge cases, intervals). The search tool looks in both.

---

## 8. The guiding question and the leak check (`question_is_safe`, `compose_reply`)

The question is the only part of the reply the model writes. A small model sometimes "helps" too much:

| Model's question | Safe? | Why |
|---|---|---|
| "Trace your loop by hand on the array 1 1. Which numbers does it look at?" | yes | points at the bug, gives nothing away |
| "Should cur start at a[0] instead of 0?" | no | says the fix ("instead of") |
| "What happens at `for x in a[1:]`?" | no | contains code |
| "Your loop skips the first element." | no | not a question, and it is the answer |

`question_is_safe` rejects a question that has code signs, fix words, no question mark, or more than 300 characters. A rejected question is replaced by a template question (given) built from the evidence, so the student always gets a question.

This is a simple filter, not a perfect one. A clever leak like "What would happen if cur started where best starts?" passes it. In Week 3 you will build a stronger leak guard and measure how often each version leaks.

---

## Links

- (Start here) Anthropic, "Building effective agents": https://www.anthropic.com/research/building-effective-agents . Read the parts on workflows vs agents and on keeping agents simple. Our tutor is a small agent inside a fixed workflow.
- (Core) Ollama, "Structured outputs": https://ollama.com/blog/structured-outputs . How to make a local model reply in a fixed JSON shape.
- (Optional) Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models": https://arxiv.org/abs/2210.03629 . The paper behind the think, act, read loop.

## What you should be able to explain after this task

- Why the model is not allowed to state facts, and which part of the code makes sure.
- What happens when the model's reply is not valid JSON, and when it claims a bug without evidence.
- Why the syntax repair happens before the agent, but the syntax fixes come after the logic in the reply.
- Why a query built from the evidence finds better notes than the student's own words.
- One way the leak check can be fooled.
