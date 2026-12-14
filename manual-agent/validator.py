"""Перевірка рішення моделі до його виконання."""

import json

# Білий список: дія -> аргументи та їхні типи
ALLOWED_ACTIONS: dict[str, dict[str, type]] = {
    "lookup_isolation_level": {"level": str},
    "lookup_anomaly": {"anomaly": str},
    "finish": {"answer": str},
}


class DecisionError(ValueError):
    """Рішення моделі порушує контракт."""


def parse_decision(raw: str) -> dict:
    try:
        decision = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as error:
        raise DecisionError(f"Відповідь не є JSON: {error}") from error
    validate_decision(decision)
    return decision


def validate_decision(decision: object) -> None:
    if not isinstance(decision, dict):
        raise DecisionError("Рішення має бути JSON-об'єктом.")
    missing = {"action", "arguments", "decision_summary"} - decision.keys()
    if missing:
        raise DecisionError(f"Немає полів: {', '.join(sorted(missing))}.")
    action = decision["action"]
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise DecisionError(
            f"Невідома дія '{action}'. Дозволені: {', '.join(ALLOWED_ACTIONS)}."
        )
    arguments = decision["arguments"]
    schema = ALLOWED_ACTIONS[action]
    if not isinstance(arguments, dict) or set(arguments) != set(schema):
        raise DecisionError(f"Дія {action} приймає лише аргументи: {', '.join(schema)}.")
    for name, expected in schema.items():
        value = arguments[name]
        if not isinstance(value, expected) or not value.strip():
            raise DecisionError(f"Аргумент '{name}' має бути непорожнім рядком.")
