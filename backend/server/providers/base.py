from dataclasses import dataclass, field
from typing import Any, Protocol

@dataclass
class Usage:
    input_tokens: int | None = None
    output_tokens: int | None = None

@dataclass
class RuneReply:
    text: str
    provider: str
    model: str
    usage: Usage
    latency_ms: float
    extras: dict[str, Any] = field(default_factory=dict)

class Provider(Protocol):
    name: str
    def invoke(self, prompt: str) -> RuneReply: ...
