import itertools, logging, os
from covexa.core.grounded import answer_from_policy
from covexa.core.llm import MODEL_FAST, MODEL_SMART

logging.basicConfig(level=logging.WARNING)
FID = os.environ["COVEXA_SAMPLE_POLICY_FILE_ID"]

QUESTIONS = {
    "simple": ("What is my policy number?", "answered"),
    "medium": ("What is the deductible?", "answered"),
    "hard":   ("Does the policy cover engine damage from flooding?", "answered"),
}
CONFIGS = [(MODEL_FAST, "low"), (MODEL_SMART, "low"), (MODEL_SMART, "medium"), (MODEL_SMART, "high")]

print(f"{'config':28} {'q':7} {'ok':3} {'thought':7} {'out_tok':>7} {'ms':>6}")
for (model, effort), (qname, (q, expect)) in itertools.product(CONFIGS, QUESTIONS.items()):
    a = answer_from_policy(FID, q, model=model, effort=effort)
    print(f"{model + '/' + effort:28} {qname:7} {'✓' if a.status == expect else '✗':3} "
          f"{str(a.thought):7} {a.output_tokens:>7} {a.latency_ms:>6.0f}")