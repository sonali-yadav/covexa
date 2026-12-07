---
name: new-eval-case
description: Add a test case to the Covexa golden set. Use when the user reports a wrong or surprising answer.
---
1. Ask for the question and the expected status (answered / not_found).
2. Append one JSON line to evals/golden_day4.jsonl.
3. Run `python -m evals.run_day4` and report the new score.