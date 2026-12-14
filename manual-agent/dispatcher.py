"""Виконання перевіреної дії над середовищем."""

from environment import lookup_anomaly, lookup_isolation_level

ACTIONS = {
    "lookup_isolation_level": lookup_isolation_level,
    "lookup_anomaly": lookup_anomaly,
}


def dispatch(action: str, arguments: dict) -> str:
    """finish сюди не потрапляє: його обробляє цикл."""
    if action not in ACTIONS:
        raise KeyError(f"Дія '{action}' не зареєстрована")
    return ACTIONS[action](**arguments)
