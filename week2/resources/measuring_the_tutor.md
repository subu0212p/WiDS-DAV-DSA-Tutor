# Measuring the tutor honestly

You have built a tutor that runs code, finds failing inputs, times programs and writes replies. Is it any good? "It worked on the three examples I tried" is not an answer. This task measures it on the **whole class bug set**, the same way for every tutor, with numbers that nobody can argue with because they are checked by running code.

**Watch first (short video):** [Machine Learning Fundamentals: The Confusion Matrix](https://www.youtube.com/watch?v=Kdsp6soqA7o) by StatQuest. The "four boxes" of section 3, drawn and explained.

*What to notice:* the video's words map to ours like this: true positive = found, false negative = missed, false positive = false alarm, true negative = quiet. In the video "positive" means "has heart disease"; for us it means "the code has a bug". One difference: in the video saying "positive" is enough, but our tutor only gets "found" if it gives a failing input that we check by running it. Saying "there is a bug" without proof counts as missed. The 3-by-3 movie example at the end is not needed.

## 0. Do this first: score six replies by hand (20 minutes)

Open `week2/tasks/task6_handson/six_replies.md`. Six tutor replies to six mentor entries. Put each one in a box (found, missed, false alarm, quiet), checking every failing input yourself with `scripts/run_code.py`. Then work out the two rates. The answers are at the end of these notes: don't look before you try.

---

## 1. The picture: two entries, scored from start to end

Real output of the tutor in no-model mode (`python scripts/eval_bugs.py --mode tools`).

**`mentors-03`**: count pairs with sum k. The code sorts and stops as soon as a number is bigger than k, which is wrong when numbers can be negative.

```
tutor says:   found_bug = True, failing input = "2 -1\n-4 3\n"
we check:     correct.py on that input prints 1
              the student's code prints 0          -> different, so the input REALLY fails
box:          found
```

**`mentors-14`**: first occurrence with binary search. The code is correct (the student asked "did I just get lucky?").

```
tutor says:   found_bug = False ("I could not find a problem ... evidence, not proof")
we check:     nothing to check
box:          quiet
```

That is the whole method. The rest of these notes explains why each rule is there.

---

## 2. Never trust the tutor's word

A tutor can say "your loop is wrong on all-negative arrays" in a very convincing way and still be wrong. Look at reply 4 in the hand exercise: the input it shows does not break the code at all.

So the scorer never reads the tutor's explanation. It takes the **input** the tutor showed and runs two programs on it:

| Correct solution | Student's code | What it means |
|---|---|---|
| finishes | different output | the input really fails: **found** |
| finishes | crashes or times out | the input really fails: **found** |
| finishes | same output | the claim is false: **missed**, and counted as "claimed a bug it could not show" |
| crashes | anything | the input breaks the problem's rules, so it proves nothing: **missed** |

This is `verify_failing_input`, the first function you write. For syntax entries it runs the copy where only the syntax was fixed, because the original doesn't compile.

---

## 3. The four boxes

Every entry lands in exactly one box:

| | The code has a problem | The code is correct |
|---|---|---|
| The tutor showed a real failing input (or, for slow code, the speed check said "too slow") | **found** | (cannot happen) |
| Anything else | **missed** | **quiet** (good) |
| The tutor said "bug" | | **false alarm** (bad) |

From the boxes come the two main numbers:

- **Detection** = found / entries with a problem. "Of the real bugs, how many did it show?"
- **False alarm rate** = false alarms / correct entries. "Of the correct programs, how often did it cry wolf?"

**Why you need both.** A tutor that says "bug!" to everything has 100% detection, and is useless: it scares students whose code is fine. A tutor that never says "bug" has 0% false alarms, and is also useless. Only the pair tells the truth. The StatQuest video (Start here) calls this table a "confusion matrix"; doctors call the two numbers sensitivity and specificity.

---

## 4. Per doubt type, and small numbers

The class bug set has entries of all 7 doubt types from the SOPs. The overall number hides a lot, so `by_doubt_type` gives the same numbers for each type. Real result of the tools-only tutor on the 15 mentor entries:

| Doubt type | Entries | Found | False alarms |
|---|---|---|---|
| fails_hidden_test | 6 | 4 of 6 (67%) | 0 of 0 |
| approach | 1 | 1 of 1 (100%) | 0 of 0 |
| crash | 1 | 1 of 1 (100%) | 0 of 0 |
| recursion_or_pointers | 2 | 2 of 2 (100%) | 0 of 0 |
| wants_hints | 1 | 1 of 1 (100%) | 0 of 0 |
| too_slow | 2 | 2 of 2 (100%) | 0 of 0 |
| why_it_works | 2 | 0 of 0 | 0 of 2 (0%) |

Two lessons in this table:
- **The 2 misses are both syntax plus logic entries** (`mentors-09`, `mentors-10`). Without a model, nobody repairs the syntax, so the logic is never tested. That is a real finding about no-model mode, and exactly what the agent with Ollama should fix. Check whether it does.
- **"1 of 1 (100%)" means almost nothing.** One entry is not a result. That is why every number is written as "k of n": the reader sees at once how much it is based on. With the whole class bug set (around 6 entries per student) the numbers become worth reading.

---

## 5. Syntax, slow code and leaks

- **Syntax plus logic entries** are scored twice. The box needs the logic bug found (on the repaired copy). Separately, "syntax lines named correctly" checks that every line in the entry's `syntax_lines` appears under "Syntax fixes" in the reply.
- **Slow entries** are found if the speed check said "too slow", or if the tutor showed an input that really times out.
- **Leaks.** A reply leaks if the model's guiding question failed `question_is_safe` (Task 5), or if a line of the correct solution, one that is not already in the student's code, appears in the reply. Short lines like `n = int(input())` are ignored. This check is simple on purpose. In Week 3 you will build a stronger one and measure it with this same table.

---

## 6. A fair comparison of three tutors

| Tutor | What it is | Model replies |
|---|---|---|
| tools | the fixed fallback plan, no model | 0 |
| agent | your Task 5 agent with Ollama | up to 6 |
| plain | Ollama reads the code alone and must give one failing input, no tools | 1 |

The **plain** tutor is the "just ask the chatbot" baseline. It is held to the same rule as the others: its input is run and checked. A model that says "there is a bug on large inputs" without an input that fails gets no credit.

**Same entries, or it's not a comparison.** The agent and plain tutors are slow, so they run on the 20 sample entries in `benchmark/eval_sample.txt`, while the tools tutor runs on everything. `compare` keeps only the entries that every tutor ran. Comparing tools on 90 entries with the agent on 20 would be comparing different exams.

Things to look for in your comparison table:
- Does the agent find more than tools alone? On which doubt types?
- How many seconds does each found bug cost?
- How often does the plain model give an input that really fails? How often does it claim a bug it cannot show?

---

## 7. Read the rows, not just the averages

The averages tell you **how much**. The rows tell you **why**. After every run, open `outputs/bug_eval_<mode>.jsonl`. Each line has the full reply. Pick:

- **one miss**: what did the tutor try? Did the stress tester run? Did the model pick the wrong tool, or stop too early?
- **one false alarm** (if there is one): what made it say "bug"? Was the evidence rule bypassed, or did a tool fail for another reason?

One more honest example from our own run: for `mentors-03` the tutor found the bug, but the notes it suggested ("Inclusion-Exclusion Principle") have nothing to do with it. The query was only the problem's title, because none of the `evidence_query` rules matched. Detection says nothing about the quality of the notes. Every number measures one thing only.

---

## Links

- (Start here) StatQuest, "Machine Learning Fundamentals: The Confusion Matrix", a short video: https://www.youtube.com/watch?v=Kdsp6soqA7o
- (Core) Hamel Husain, "Your AI Product Needs Evals": https://hamel.dev/blog/posts/evals/ . Why teams that measure their AI systems improve them faster, and why reading the traces matters.
- (Optional) Google Machine Learning Crash Course, "Accuracy, recall, precision, and related metrics": https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall

## What you should be able to explain after this task

- Why a bug only counts as found when its input is run and checked.
- The four boxes, and why detection and false alarm rate must be read together.
- Why "1 of 1" is not a result, and why we write "k of n".
- Why the three tutors must be compared on the same entries.
- One thing your tutor is bad at, with an entry from your own results as proof.

---

## Answers to the hand exercise (section 0)

1. `mentors-03`: **found**. The input really fails (1 expected, 0 printed).
2. `mentors-14`: **quiet**. Correct code, no bug claimed.
3. `mentors-15`: **false alarm**. Correct code, and the tutor claimed a bug with no input at all.
4. `mentors-01`: **missed**. It looks convincing, but run it: on `-1 -2 -3` the code prints -1, which is right. The tutor claimed a bug it could not show.
5. `mentors-12`: **missed**. Slow code, and the speed check never ran.
6. `mentors-09`: **missed**. The syntax part is right, but the logic was never checked.

Detection = 1 of 4 (25%). False alarm rate = 1 of 2 (50%). Reply 4 is the one that fools most people.
