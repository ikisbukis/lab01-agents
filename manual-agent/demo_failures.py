"""Дві відмови без API: сценарій замість рішень моделі."""

import json

from loop import run_agent


def decision(action: str, **arguments: str) -> str:
    return json.dumps(
        {"action": action, "arguments": arguments, "decision_summary": "сценарій"},
        ensure_ascii=False,
    )


def scripted(*replies: str):
    queue = list(replies)
    return lambda observation: queue.pop(0)


print("=== Відмова 1: невідома дія ===")
state = run_agent(
    "Що таке dirty read?",
    decide_fn=scripted(
        decision("delete_database", name="prod"),
        decision("lookup_anomaly", anomaly="dirty_read"),
        decision("finish", answer="Dirty read - читання незафіксованих даних."),
    ),
)
print(f"stop_reason = {state.stop_reason}")

print("\n=== Відмова 2: ціль недосяжна, зупинка за MAX_STEPS ===")
state = run_agent(
    "Що таке lost update?",
    decide_fn=lambda observation: decision("lookup_anomaly", anomaly="lost_update"),
    max_steps=4,
)
print(f"stop_reason = {state.stop_reason} (max_steps=4)")
