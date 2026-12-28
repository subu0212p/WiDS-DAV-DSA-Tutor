# Task 5: The Tutor's Brain (the agent)

**Time:** about 5 hours in total (1 hour reading, 2.5 hours coding, 1 hour trying it, 15 minutes report)
**File you edit:** `tutor/agent.py`
**Tests:** `pytest tests/week2/test_task5_agent.py -v` (graded). Optional: `pytest tests/week2/test_task5_agent_optional.py -v`
**Marks:** 10 (8 for the mandatory tests, 2 for the report)
**Mandatory:** `parse_action`, `run_agent`, `compose_reply`. **Optional (no marks):** `evidence_query`, `question_is_safe`.

> **Mandatory and optional.** Only the mandatory part is graded. Each optional function already has a one-line stand-in, so the tutor still runs if you skip it. Write it if you want to go further; its tests are in the `_optional` test file and carry no marks.

---

## Why this task matters

Tasks 1 to 4 built tools. A student does not say "please stress test my code"; they say "it fails test 7" or "TLE" or "is this really correct?". This task builds the part that reads the doubt, chooses the tools, and writes a reply that teaches: the logic problem first, with evidence and one guiding question, then the syntax fixes, then what to read.

## What you will learn (the verdict for this task)

When you finish, you **can explain**:
- the think, act, read loop (ReAct), and why our model picks **one tool at a time**
- why the model chooses tools but never states facts, and how the evidence rule enforces it
- what the tutor does when the model's reply can't be read, or when there is no model at all
- why a search query built from the evidence finds better notes than the student's words
- why the syntax repair happens first, but the syntax fixes come last in the reply
- what a "leak" is (giving away the answer), and one way a simple leak check can be fooled

And you **can build**:
- `parse_action`: reads a messy model reply, or says clearly what is wrong with it
- `run_agent`: the loop, with a step limit, one retry, the evidence rule and the fallback plan
- `evidence_query`: a notes-search query made from the tool results
- `question_is_safe`: rejects a guiding question that contains code or the fix
- `compose_reply`: the reply in the right order

## What this task is NOT

- It does not teach the model anything new. No fine-tuning: the tools carry the facts.
- It is not the hint ladder (several hints, from vague to specific). That is Week 3. This week the reply has one question.
- It is not a strong leak guard. `question_is_safe` is a simple filter on purpose; Week 3 measures and improves it.

---

## Step 1: Read (about 1 hour)

Read [Building the tutor's brain](../resources/building_the_tutors_brain.md), all 8 sections. Section 3 is the full prompt, word for word: read it slowly. Then read the "Start here" and "Core" links at the end.

Also skim the `patterns/` folder (10 short notes written by the mentors). The tutor searches them together with CP-Algorithms.

## Step 2: Write the functions (about 2 hours, plus 30 minutes for the optional ones)

Open `tutor/agent.py`. The docstrings give the exact steps. Given: the prompt, the tool wrappers (`tutor/tools/registry.py`, they call your Task 3 and 4 code), the syntax gate `prepare_code`, `fallback_plan`, `template_question`, `solve_doubt` (which joins everything) and `ollama_chat`.

| Function | What it does | About how long |
|---|---|---|
| `parse_action(reply, tool_names)` | Finds the JSON in the reply and checks the tool name and args. | 15 lines |
| `run_agent(ctx, chat, tools)` | The loop: at most 6 replies, 1 retry, the evidence rule, then the fallback plan. | 35 lines |
| `evidence_query(ctx, evidence)` **(optional)** | The problem's title plus words from the first failed tool result. | 15 lines |
| `question_is_safe(question)` **(optional)** | No code signs, no fix words, ends with "?", at most 300 characters. | 8 lines |
| `compose_reply(ctx, evidence, question, notes)` | Logic part first, then syntax fixes, then "To read". | 20 lines |

Run the tests after each one:

```bash
pytest tests/week2/test_task5_agent.py -v -k parse
pytest tests/week2/test_task5_agent.py -v -k run_agent
pytest tests/week2/test_task5_agent.py -v -k compose
pytest tests/week2/test_task5_agent.py -v
pytest tests/week2/test_task5_agent_optional.py -v      # optional: evidence_query and question_is_safe
```

**Done when:** all 17 tests in `test_task5_agent.py` pass. Without the optional functions, the notes search uses the problem title and the question, and the reply always uses the safe template question instead of the model's. They use a **fake model** that replies from a script, so they need no Ollama, run in about a second, and give the same result on every laptop.

## Step 3: Try it on 2 mentor doubts (about 30 minutes)

Set up Ollama first (setup guide, "Week 2" section) and put the model that suits your laptop in `.env`. Then run the tutor on 2 mentor entries:

```bash
python scripts/agent.py --bug mentors-01 --show-steps   # fails a hidden test
python scripts/agent.py --bug mentors-14 --show-steps   # correct code: "is it really right?"
```

Optional, if you have time: `mentors-05` (crash), `mentors-11` (too slow) and `mentors-09` (does not compile, and a logic bug; needs `verify_repair` from Task 1).

`--show-steps` prints every model reply and every tool result. Every run is also saved in `outputs/traces/agent.jsonl`.

**Laptop with little RAM?** Add `--no-model` to every command. The tutor then uses the fixed fallback plan and a template question. You lose no marks for this; answer the questions below for what you see.

Things to look at, for each run:
- Which tools did the model choose, and in which order? Would you have chosen the same?
- Did it ever reply with something that wasn't valid JSON? Did the retry fix it?
- Is every fact in "What I found" really in a tool result?
- Is the guiding question useful? Does it give the answer away?
- For `mentors-14`, does the tutor admit it found nothing, or does it invent a bug?
- For `mentors-09` (optional), does the syntax repair work with your model? Is the logic part before the syntax part?

This part is not graded separately. Use what you saw in your report.

---

## Step 4: Report (about 15 minutes)

Add the "Task 5" section to `reports/week2.md`, **in your own words**:

1. What I tried first
2. What went wrong or confused me
3. What I did about it (docs, a friend, AI, all fine to mention)
4. One thing I understand now

## What to submit

Step by step, with what your fork must contain: [How to submit](../README.md#how-to-submit).

Push your code and `reports/week2.md` to your **public** fork. At the end of the week, fill in the Week 2 response form with your repository link (same form as Week 1).

## Marks (10)

| Part | Marks |
|---|---|
| Mandatory tests: all 17 in `test_task5_agent.py` pass gives 8 (in proportion to tests passed) | 8 |
| Report section written, in your own words | 2 |

## Help policy

You may use AI to understand ideas and error messages. Write the graded code yourself. The report must be typed by you.

---

## Common problems

| Problem | What to do |
|---|---|
| `parse_action` fails on a reply with ```json fences | Take the text from the first `{` to the LAST `}` (`rfind`), not the first `}`. |
| The loop never stops in a test | Count every model reply, including unreadable ones and ones rejected by the evidence rule. |
| `test_run_agent_enforces_the_evidence_rule` fails | Before accepting `found_bug: true`, check `any(r.failed for r in result.evidence)`. If none failed, send `NO_EVIDENCE` and continue the loop. |
| The fallback runs a tool twice | Skip tools that are already in `result.tools_used`. Stop at the first failed result. |
| `compose_reply` shows the syntax part first | The logic part is always first, even when the code could not run. |
| `ConnectionError` with Ollama | Is Ollama running (`ollama serve`, or the app)? Is `LLM_BASE_URL=http://localhost:11434/v1` in `.env`? Did you `ollama pull` the model? |
| Each model reply takes over a minute | Use a smaller model from the setup guide, or `--no-model`. |
| The model always calls `run_samples` again and again | That is a real weakness of small models. The 6-reply limit and the fallback handle it. Write about it in your report. |

## Looking ahead

Task 6 measures the whole tutor on the bug set: for each kind of doubt, how often does it find the bug, how often does the question leak the answer, and is the agent better than just the stress tester, or than asking the model directly?
