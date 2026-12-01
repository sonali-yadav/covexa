import logging
from covexa.core.llm import client, _call, MODEL_SMART
from covexa.core.enums import StopReason
from covexa.core.tools import TOOLS, execute


log = logging.getLogger(__name__)

SYSTEM = """You are Covexa's servicing assistant for motor insurance customers.
Use tools to look things up; never guess policy or claim details.
If you need an ID the customer hasn't given, ask for it."""


class AgentLoopError(Exception):
    pass


def run(user_message: str, *, max_turns: int = 6) -> str:
    messages = [{"role": "user", "content": user_message}]
    for turn in range(1, max_turns + 1):
        resp = _call(client.messages.create, model=MODEL_SMART, max_tokens=2000,
                     system=SYSTEM, tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": resp.content})     # echo ALL of it back to assistant

        if StopReason.parse(resp.stop_reason) != StopReason.TOOL_USE:
            return "".join(b.text for b in resp.content if b.type == "text")

        results = []
        for block in resp.content:  # handle every call if multiple calls given by assistant
            if block.type == "tool_use":
                output, is_err = execute(block.name, block.input)
                log.info("turn %d: %s(%s) -> error=%s", turn, block.name, block.input, is_err)
                results.append({"type": "tool_result", "tool_use_id": block.id,   # matching id else 400
                                "content": output, "is_error": is_err})          
        messages.append({"role": "user", "content": results})                # all results, one message

    raise AgentLoopError(f"no final answer after {max_turns} turns")
