"""
Shared enums for Covexa. Every fixed set of strings lives here, never inline.

StrEnum members ARE strings, so they compare equal to raw API values:
    StopReason.END_TURN == "end_turn"  -> True
That means no conversion is needed when comparing against SDK responses.
"""
from enum import StrEnum


class StopReason(StrEnum):
    """Why Claude stopped generating (response.stop_reason)."""
    END_TURN = "end_turn"                                        # finished naturally
    MAX_TOKENS = "max_tokens"                                    # hit max_tokens cap
    STOP_SEQUENCE = "stop_sequence"                              # emitted one of the stop_sequences
    TOOL_USE = "tool_use"                                        # wants the code to run a tool
    PAUSE_TURN = "pause_turn"                                    # server-tool loop paused; send content back
    REFUSAL = "refusal"                                          # declined to respond
    MODEL_CONTEXT_WINDOW_EXCEEDED = "model_context_window_exceeded"  # reply filled the context window

    @classmethod
    def parse(cls, value: str | None) -> "StopReason | None":
        """Tolerant conversion: returns None for unknown or new values instead of crashing."""
        try:
            return cls(value) if value is not None else None
        except ValueError:
            return None

    @property
    def is_truncated(self) -> bool:
        """The reply was cut off. Never show it as complete."""
        return self in _TRUNCATED

    @property
    def is_complete(self) -> bool:
        """Safe to use as a finished answer."""
        return self in _COMPLETE


_TRUNCATED = frozenset({StopReason.MAX_TOKENS, StopReason.MODEL_CONTEXT_WINDOW_EXCEEDED})
_COMPLETE = frozenset({StopReason.END_TURN, StopReason.STOP_SEQUENCE})


class AnswerStatus(StrEnum):
    """Outcome of a grounded policy answer."""
    ANSWERED = "answered"
    NOT_FOUND = "not_found"
    UNGROUNDED = "ungrounded"
    TRUNCATED = "truncated"


class ServiceIntent(StrEnum):
    """What a customer message is asking for."""
    ADDRESS_CHANGE = "address_change"
    NOMINEE_UPDATE = "nominee_update"
    ADD_ON = "add_on"
    CANCELLATION = "cancellation"
    CLAIM_STATUS = "claim_status"
    QUESTION = "question"
    UNKNOWN = "unknown"