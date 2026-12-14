"""Побудова спостереження: те, що модель бачить на кожному кроці."""

from state import AgentState


def build_observation(state: AgentState) -> str:
    lines = [f"МЕТА: {state.goal}", f"КРОК: {state.step}", "ІСТОРІЯ:"]
    if not state.history:
        lines.append("(ще немає дій)")
    for record in state.history:
        decision = record["decision"]
        if decision is None:
            call = "некоректне рішення"
        else:
            call = f"{decision['action']}({decision['arguments']})"
        lines.append(f"- крок {record['step']}: {call} -> {record['observation']}")
    return "\n".join(lines)
