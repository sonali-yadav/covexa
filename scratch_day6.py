"""
Day 5 scratch test: structured extraction of customer messages.

Run from the repo root:
    python scratch_day5.py

Each case states what a correct extraction looks like, and the script checks it.
Like the Day 4 eval, this calls the real API, so results can vary slightly between runs.
"""
import logging

from covexa.core.agent_loop import run

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)       # hide HTTP request noise

for m in [
    "What add-ons do I have on CVX-2026-0042?",                               # 1 call
    "What's the status of claim CLM-7781, and what's my deductible on CVX-2026-0042?",  # parallel: 2 calls in one turn
    "What's on Sonali Shukla's policy?",                                      # should ASK, not call with a name
    "Change my address on CVX-2026-0042 to 14 Baner Road, Pune 411045",       # write: pending approval
    "Check policy CVX-2026-9999",                                             # not_found: does it recover?
]:
    print(">>", m, "\n", run(m), "\n")