"""Середовище агента: рівні ізоляції транзакцій SQL (варіант 10).

Джерело всіх фактів: PostgreSQL Documentation, 13.2 "Transaction Isolation"
https://www.postgresql.org/docs/current/transaction-iso.html
Описано модель SQL-стандарту. Реальна СКБ може бути суворішою за стандарт.
"""

ISOLATION_LEVELS = {
    "read_uncommitted": (
        "Read Uncommitted (read_uncommitted): найслабший рівень за SQL-стандартом. "
        "Допускає dirty_read, non_repeatable_read і phantom_read. "
        "У PostgreSQL поводиться як Read Committed."
    ),
    "read_committed": (
        "Read Committed (read_committed): транзакція бачить лише зафіксовані дані. "
        "Запобігає dirty_read, але допускає non_repeatable_read і phantom_read. "
        "Це типовий рівень у PostgreSQL."
    ),
    "repeatable_read": (
        "Repeatable Read (repeatable_read): запобігає dirty_read і "
        "non_repeatable_read, але за SQL-стандартом допускає phantom_read. "
        "Реалізація PostgreSQL не допускає і phantom_read."
    ),
    "serializable": (
        "Serializable (serializable): найсуворіший рівень. Результат такий, ніби "
        "транзакції виконувалися по черзі, тому не допускає dirty_read, "
        "non_repeatable_read і phantom_read."
    ),
}

ANOMALIES = {
    "dirty_read": (
        "Dirty read (dirty_read): транзакція читає дані, записані паралельною "
        "незафіксованою транзакцією. Запобігається, починаючи з read_committed."
    ),
    "non_repeatable_read": (
        "Non-repeatable read (non_repeatable_read): повторне читання тих самих даних "
        "показує, що їх змінила інша зафіксована транзакція. Запобігається, "
        "починаючи з repeatable_read."
    ),
    "phantom_read": (
        "Phantom read (phantom_read): повторний запит за тією самою умовою повертає "
        "інший набір рядків через іншу зафіксовану транзакцію. За SQL-стандартом "
        "запобігається лише на рівні serializable."
    ),
}


def _normalize(name: str) -> str:
    """'Read-Committed' і 'read committed' -> 'read_committed'."""
    return "_".join(name.lower().replace("-", " ").replace("_", " ").split())


def _lookup(table: dict[str, str], name: str) -> str:
    key = _normalize(name)
    if key in table:
        return table[key]
    return f"NOT_FOUND: об'єкта '{name}' немає. Відомі: {', '.join(table)}."


def lookup_isolation_level(level: str) -> str:
    """Return facts about one SQL transaction isolation level.

    Args:
        level: Level identifier: read_uncommitted, read_committed,
            repeatable_read or serializable.

    Returns:
        Description of the level, or a string starting with NOT_FOUND.
    """
    return _lookup(ISOLATION_LEVELS, level)


def lookup_anomaly(anomaly: str) -> str:
    """Return facts about one transaction anomaly (read phenomenon).

    Args:
        anomaly: Anomaly identifier: dirty_read, non_repeatable_read
            or phantom_read.

    Returns:
        Description of the anomaly, or a string starting with NOT_FOUND.
    """
    return _lookup(ANOMALIES, anomaly)
