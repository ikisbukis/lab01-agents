import pytest

from dispatcher import dispatch
from environment import lookup_anomaly, lookup_isolation_level
from validator import DecisionError, validate_decision


def make(action, **arguments):
    return {"action": action, "arguments": arguments, "decision_summary": "тест"}


def test_existing_level():
    assert "Read Committed" in lookup_isolation_level("read_committed")


def test_existing_anomaly():
    assert "Dirty read" in lookup_anomaly("dirty_read")


def test_missing_object():
    assert lookup_isolation_level("snapshot").startswith("NOT_FOUND")


@pytest.mark.parametrize("name", ["Read-Committed", "read committed"])
def test_argument_normalization(name):
    assert lookup_isolation_level(name) == lookup_isolation_level("read_committed")


def test_lookup_is_deterministic():
    assert lookup_anomaly("phantom_read") == lookup_anomaly("phantom_read")


def test_validator_accepts_correct_decision():
    validate_decision(make("lookup_anomaly", anomaly="dirty_read"))


def test_validator_rejects_unknown_action():
    with pytest.raises(DecisionError):
        validate_decision(make("delete_database", name="prod"))


@pytest.mark.parametrize("arguments", [{}, {"name": "x"}, {"level": 5}, {"level": "  "}])
def test_validator_rejects_bad_arguments(arguments):
    with pytest.raises(DecisionError):
        validate_decision(make("lookup_isolation_level", **arguments))


def test_dispatcher_blocks_unknown_action():
    with pytest.raises(KeyError):
        dispatch("delete_database", {})
