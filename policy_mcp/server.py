"""Covexa policy MCP server: exposes policy lookups to any MCP host."""

import json
from mcp.server.fastmcp import FastMCP
from covexa.core import tools as t


mcp = FastMCP("covexa-policy")


def _unwrap(result: tuple[dict, bool]) -> dict:
    out, is_err = result
    if is_err:
        raise ValueError(json.dumps(out))  # FastMCP turns exceptions into isError tool results
    return out


@mcp.tool()
def get_policy(policy_number: str) -> dict:
    """Look up one customer's motor policy: status, vehicle, IDV, deductible and add-ons.
    policy_number has the format CVX-YYYY-NNNN (e.g. CVX-2026-0042), never a name or phone number.
    If the customer hasn't given it, ask for it instead of calling this tool."""

    return _unwrap(t.get_policy(policy_number=policy_number))


@mcp.tool()
def get_claim_status(claim_id: str):
    """Get the current status of a claim. claim_id has the format CLM-NNNN (e.g. CLM-7781)."""

    return _unwrap(t.get_claim_status(claim_id=claim_id))


@mcp.resource("policy://{policy_number}/summary")
def policy_summary(policy_number: str) -> str:
    """Read-only one-page summary of a policy, for attaching as context."""

    p = _unwrap(t.get_policy(policy_number))
    return (f"Policy {policy_number}: {p['status']}, vehicle {p['vehicle']}, IDV ₹{p['idv_inr']:,}, "
            f"deductible ₹{p['deductible_inr']:,}, add-ons: {', '.join(p['add_ons'])}")


@mcp.prompt()
def explain_policy(policy_number: str) -> str:
    """Returns a prompt that explains a customer's policy in plain language."""
    return (f"Look up policy {policy_number} with get_policy and explain the customer's cover "
            f"in plain English, in 5 bullet points. Mention add-ons and the deductible.")


if __name__ == "__main__":
    mcp.run()  # stdio by default
    # mcp.run(transport="streamable-http")  # serves at http://localhost:8000/mcp