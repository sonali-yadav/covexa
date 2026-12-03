import logging, os
import time
from dataclasses import dataclass, field
from covexa.core.llm import client, _call, FILES_BETA, MODEL_SMART, MAX_TOKENS
from dotenv import load_dotenv
from covexa.core.enums import StopReason, AnswerStatus


load_dotenv()
log = logging.getLogger("covexa.llm")
NOT_FOUND = "NOT_FOUND"

SYSTEM = f"""You are Covexa's policy assistant for a single customer's policy.
Rules:
- Answer ONLY from the policy document provided. Do not use general insurance knowledge.
- If the document does not contain the answer, reply with exactly {NOT_FOUND} and nothing else.
- Keep answers to 1-3 sentences, in plain English.
- Only state that something is covered if the document explicitly says so. Do not infer 
cover from general wording. If the document is silent on the specific item, 
reply NOT_FOUND.
-For questions with many items, list the 5 most important, then say how many more 
there are and offer to list them."""


@dataclass
class Citation:
    quote: str
    page_from: int
    page_to: int


@dataclass
class GroundedAnswer:
    status: str  # "answered" | "not_found" | "ungrounded" | "truncated"
    text: str
    citations: list[Citation] = field(default_factory=list)
    output_tokens: int = 0
    input_tokens: int = 0
    latency_ms: float = 0
    thought: bool = False
    cache_read: int = 0
    cache_write: int = 0


def answer_from_policy(file_id: str, question: str, *, title="Policy Document", 
                       model=MODEL_SMART, effort: str | None = None, max_tokens=int(MAX_TOKENS)) -> GroundedAnswer:
    extra = {}
    if effort:
        extra = {"thinking": {"type": "adaptive"}, "output_config": {"effort": effort}}
    
    started = time.perf_counter()
    response = _call(
        client.beta.messages.create,
        model=model, max_tokens=max_tokens, betas=[FILES_BETA], 
        system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[
            {"role": "user", "content": [
                {"type": "document", "source": {"type": "file", "file_id": file_id},
                 "title": title, "citations": {"enabled": True},
                 "cache_control": {"type": "ephemeral"}},
                {"type": "text", "text": question},
            ]}
        ], **extra
    )
    latency_ms = (time.perf_counter() - started) * 1000
    log.info("blocks=%s output_tokens=%d max=%d",
         [b.type for b in response.content], response.usage.output_tokens, max_tokens)

    parts, cites = [], []
    for block in response.content:
        if block.type != "text":
            continue
        parts.append(block.text)
        for c in block.citations or []:
            if c.type == "page_location":
                cites.append(Citation(c.cited_text.strip(), 
                                      c.start_page_number, c.end_page_number - 1))
    text = "".join(parts).strip()

    # layer 3: deterministic check which won't trust the model's wording
    stop = StopReason.parse(response.stop_reason)
    if stop and stop.is_truncated:
        answer = GroundedAnswer(AnswerStatus.TRUNCATED, text=text, citations=cites)
    elif text.startswith(NOT_FOUND):
        answer = GroundedAnswer(AnswerStatus.NOT_FOUND, text)
    elif not cites:
        answer = GroundedAnswer(AnswerStatus.UNGROUNDED, text)
    else:
        answer = GroundedAnswer(AnswerStatus.ANSWERED, text, cites)

    usage = response.usage
    answer.thought = any(b.type == "thinking" for b in response.content)
    answer.output_tokens = usage.output_tokens
    answer.input_tokens = usage.input_tokens
    answer.cache_read = usage.cache_read_input_tokens or 0
    answer.cache_write = usage.cache_creation_input_tokens or 0
    answer.latency_ms = latency_ms
    return answer
