"""Тести інструментів і конфігурації агента без звернень до API."""

from app.agent import root_agent
from app.environment import lookup_anomaly, lookup_isolation_level


def test_existing_object() -> None:
    assert "Serializable" in lookup_isolation_level("serializable")


def test_missing_object() -> None:
    assert lookup_anomaly("lost_update").startswith("NOT_FOUND")


def test_agent_has_own_tools() -> None:
    names = [getattr(tool, "__name__", "") for tool in root_agent.tools]
    assert names == ["lookup_isolation_level", "lookup_anomaly"]
