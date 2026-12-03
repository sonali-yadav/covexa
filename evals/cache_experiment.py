import os
from covexa.core.grounded import answer_from_policy

FID = os.environ["COVEXA_SAMPLE_POLICY_FILE_ID"]
PRICE_IN = 3.00   # $ per million input tokens for your model; check the pricing page and update this

qs = ["What is the deductible?", "Is zero dep included?", "What's my policy number?",
      "How many days to file a claim?", "Is flood covered?"]

total_cached = total_uncached = 0.0
for q in qs:
    a = answer_from_policy(FID, q)
    cached_cost = (a.input_tokens + 1.25 * a.cache_write + 0.10 * a.cache_read) * PRICE_IN / 1e6
    uncached_cost = (a.input_tokens + a.cache_write + a.cache_read) * PRICE_IN / 1e6
    total_cached += cached_cost
    total_uncached += uncached_cost
    print(f"write={a.cache_write:>6} read={a.cache_read:>6} fresh={a.input_tokens:>5}  {q}")

print(f"\ninput cost with caching: ${total_cached:.5f}   without: ${total_uncached:.5f}   "
      f"saved: {100 * (1 - total_cached / total_uncached):.0f}%")