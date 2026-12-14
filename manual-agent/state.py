"""Стан агента."""

from dataclasses import dataclass, field


@dataclass
class AgentState:
    goal: str
    step: int = 0
    llm_calls: int = 0
    actions_done: int = 0
    history: list[dict] = field(default_factory=list)
    final_answer: str | None = None
    stop_reason: str | None = None
