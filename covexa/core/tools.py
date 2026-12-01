import json, re, uuid

POLICY_RE = re.compile(r"^CVX-\d{4}-\d{4}$")
CLAIM_RE = re.compile(r"^CLM-\d{4}$")

_POLICIES = {
    "CVX-2026-0042": {"holder": "S. Shukla", "vehicle": "MH12 AB 1234", "status": "active",
                      "idv_inr": 650000, "deductible_inr": 2000, "add_ons": ["zero_dep", "engine_protect"],
                      "address": "Wakad, Pune", "phone": "98xxxxxx10", "internal_risk_score": 0.37},
}
_CLAIMS = {"CLM-7781": {"policy": "CVX-2026-0042", "status": "surveyor_assigned", "updated": "2026-11-27"}}


def _err(code, **extra):
    return {"error": code, **extra}, True


def get_policy(policy_number: str):
    if not POLICY_RE.match(policy_number):
        return _err("invalid_format", expected_format="CVX-YYYY-NNNN, e.g. CVX-2026-0042",
                    hint="Ask the customer for their policy number; do not guess it.")
    p = _POLICIES.get(policy_number)
    if not p:
        return _err("not_found", hint="Tell the customer no policy matches and ask them to recheck the number.")
    # Response shaping: only what the assistant needs. No phone, no internal risk score.
    return {k: p[k] for k in ("status", "vehicle", "idv_inr", "deductible_inr", "add_ons")}, False


def get_claim_status(claim_id: str):
    if not CLAIM_RE.match(claim_id):
        return _err("invalid_format", expected_format="CLM-NNNN, e.g. CLM-7781")
    c = _CLAIMS.get(claim_id)
    return (c, False) if c else _err("not_found")


def request_address_change(policy_number: str, new_address: str):
    if policy_number not in _POLICIES:
        return _err("not_found")
    # Write action: never applied directly. A human approves later (enforced by a hook on Day 12).
    return {"status": "pending_approval", "request_id": f"REQ-{uuid.uuid4().hex[:6].upper()}",
            "message": "A Covexa adjuster will confirm within 1 working day."}, False


TOOLS = [
    {"name": "get_policy",
     "description": ("Look up one customer's motor policy: status, vehicle, IDV, deductible and add-ons. "
                     "Use it before answering anything about a specific customer's cover. "
                     "policy_number is the policy ID in the format CVX-YYYY-NNNN (e.g. CVX-2026-0042), "
                     "never a name or phone number. If the customer hasn't given it, ask them for it "
                     "instead of calling this tool."),
     "input_schema": {"type": "object",
                      "properties": {"policy_number": {"type": "string", "description": "e.g. CVX-2026-0042"}},
                      "required": ["policy_number"]}},
    {"name": "get_claim_status",
     "description": ("Get the current status of a claim. claim_id has the format CLM-NNNN (e.g. CLM-7781). "
                     "If the customer only gives a policy number, ask for the claim ID."),
     "input_schema": {"type": "object",
                      "properties": {"claim_id": {"type": "string", "description": "e.g. CLM-7781"}},
                      "required": ["claim_id"]}},
    {"name": "request_address_change",
     "description": ("Create an address-change REQUEST for a policy. It does NOT change the address; "
                     "a human adjuster must approve it. Only call when the customer has given both "
                     "the policy number and the complete new address."),
     "input_schema": {"type": "object",
                      "properties": {"policy_number": {"type": "string"},
                                     "new_address": {"type": "string", "description": "Full address including city"}},
                      "required": ["policy_number", "new_address"]}},
]

_REGISTRY = {"get_policy": get_policy, "get_claim_status": get_claim_status,
             "request_address_change": request_address_change}


def execute(name: str, args: dict) -> tuple[str, bool]:
    fn = _REGISTRY.get(name)
    if fn is None:
        out, is_err = _err("unknown_tool", available=list(_REGISTRY))
    else:
        try:
            out, is_err = fn(**args)
        except TypeError as e:                      # wrong or missing arguments
            out, is_err = _err("bad_arguments", detail=str(e))
    return json.dumps(out), is_err