"""LLM-as-judge for faithfulness, calibrated against your own labels."""
import csv, os
from pydantic import BaseModel
from covexa.core.grounded import answer_from_policy
from covexa.core.llm import client, MODEL_SMART

class Verdict(BaseModel):
    reason: str          # reason first, then verdict
    faithful: bool

JUDGE = """You grade an insurance assistant's answer for FAITHFULNESS.
PASS only if every factual claim in the answer is directly supported by the cited quotes.
FAIL if any claim is missing from the quotes or goes beyond them, even if it is plausibly true.
An answer of exactly NOT_FOUND makes no factual claims: PASS it."""

def judge(question, answer):
    quotes = "\n".join(f"- p{c.page_from}: {c.quote}" for c in answer.citations) or "(no citations)"
    r = client.messages.parse(model=MODEL_SMART, max_tokens=800, system=JUDGE, output_format=Verdict,
        messages=[{"role": "user", "content":
                   f"<question>{question}</question>\n<answer>{answer.text}</answer>\n<quotes>\n{quotes}\n</quotes>"}])
    return r.parsed_output

# evals/human_labels.csv has columns: question,human_faithful   (you fill in 1 or 0 after reading each answer)
fid = os.environ["COVEXA_SAMPLE_POLICY_FILE_ID"]
rows = list(csv.DictReader(open("evals/human_labels.csv")))
agree = 0
for row in rows:
    ans = answer_from_policy(fid, row["question"])
    v = judge(row["question"], ans)
    human = row["human_faithful"] == "1"
    agree += v.faithful == human
    flag = "" if v.faithful == human else "  ← DISAGREE"
    print(f"judge={v.faithful!s:5} human={human!s:5}{flag}  {row['question']}\n      {v.reason}")
print(f"\nJudge–human agreement: {agree}/{len(rows)} = {100*agree/len(rows):.0f}%")