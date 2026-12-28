# Reference results (for students without a model)

Students whose laptops cannot run Ollama use these files instead of running agent and plain mode:

```bash
cp benchmark/results/bug_eval_agent.jsonl benchmark/results/bug_eval_plain.jsonl outputs/
python scripts/eval_bugs.py --compare
```

## For mentors: how to make them (once, after the class entries are merged)

1. Update `benchmark/eval_sample.txt` to the final 20 entries (every doubt type, both languages).
2. Use the mentors' solution code (the full `tutor/` from the mentor zip), with Ollama running and
   `LLM_MODEL=qwen3.5:4b` in `.env`.
3. Run:

```bash
python scripts/eval_bugs.py --mode agent --sample
python scripts/eval_bugs.py --mode plain --sample
cp outputs/bug_eval_agent.jsonl outputs/bug_eval_plain.jsonl benchmark/results/
```

4. Say in the group which model made them. Commit the two files to the course repo.
