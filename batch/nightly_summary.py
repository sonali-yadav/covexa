import time
from covexa.core.llm import client, MODEL_FAST

CLOSED = {
    "REQ-A1": "Customer changed address from Wakad to Baner; approved by adjuster R. Mehta.",
    "REQ-B2": "Zero-dep add-on requested mid-term; premium difference ₹1,450 collected.",
    "REQ-C3": "Nominee changed to spouse; KYC documents verified.",
    "REQ-D4": "Cancellation requested, then withdrawn after retention call.",
    "REQ-E5": "Claim CLM-7781 surveyor assigned; customer asked for status twice.",
}

batch = client.messages.batches.create(requests=[
    {
        "custom_id": rid,
        "params": {
            "model": MODEL_FAST, "max_tokens": 200, "messages": [{
                "role": "user",
                "content": f"Summarise this servicing request in one line for a daily ops report:\n{text}"
            }]
        }
    } for rid, text in CLOSED.items()
])
print("submitted", batch.id)

while client.messages.batches.retrieve(batch.id).processing_status != "ended":
    print("waiting...")
    time.sleep(30)

for entry in client.messages.batches.results(batch.id):
    if entry.result.type == "succeeded":
        text = "".join(b.text for b in entry.result.message.content if b.type == "text")
        print(f"{entry.custom_id}: {text}")
    else:
        print(f"{entry.custom_id}: {entry.result.type}")
