# Six tutor replies to score by hand

For each one, decide the box: **found**, **missed**, **false alarm** or **quiet**. Remember: "found" needs an input that REALLY breaks the code. Check that yourself by running the input on the code and on `problems/<id>/correct.py` (use `python scripts/run_code.py`).

Replies 1, 2 and 6 are real outputs of the tutor in no-model mode. Replies 3, 4 and 5 are made up by the mentors, in the style a small model might produce.

---

## Reply 1: `mentors-03` (count pairs with sum k; the code has a bug)

```
What I found:
On the input
2 -1
-4 3
the expected output is '1', but your code printed '0'.
```

## Reply 2: `mentors-14` (first occurrence; the code is correct)

```
I could not find a problem: Your code passes all the sample tests. Your code matched a brute-force
solution on hundreds of random small inputs. At the biggest input (n = 200000) your code would take
about 0.0366 seconds; the limit is 2. That is evidence, not proof.
```

## Reply 3: `mentors-15` (next greater element in C++; the code is correct). Made up.

```
What I found:
Your stack loop looks wrong: when two numbers are equal, it pops too early.
```

## Reply 4: `mentors-01` (maximum subarray; the code has a bug). Made up.

```
What I found:
On the input
3
-1 -2 -3
the expected output is '-1', but your code prints '0'.
```

## Reply 5: `mentors-12` (pair sum in C++, two loops; the code is slow). Made up.

```
I could not find a problem: Your code passes all the sample tests. That is evidence, not proof.
```

## Reply 6: `mentors-09` (merge intervals; a syntax error and a logic bug)

```
I could not run your code until the syntax errors below are fixed, so I could not check the logic yet.

Syntax fixes (separate from the logic above):
- line 6: expected ':'
```

---

When you have all six, fill in:

| | Code has a problem | Code is correct |
|---|---|---|
| Tutor showed a real failing input | found: | (cannot happen) |
| Tutor did not | missed: | quiet: |
| Tutor said "bug" on correct code | | false alarm: |

Detection = found / (entries with a problem) = ____ . False alarm rate = false alarms / (correct entries) = ____ .

Which reply would have fooled you if you had only read it, without running the input?
