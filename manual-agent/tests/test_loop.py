"""Тести циклу без звернень до API: замість моделі сценарій."""

import json

import config
from loop import run_agent


def make(action, **arguments):
    return json.dumps({"action": action, "arguments": arguments, "decision_summary": "тест"})


def scripted(*replies):
    queue = list(replies)
    return lambda observation: queue.pop(0)


LOOKUP = make("lookup_anomaly", anomaly="dirty_read")
FINISH = make("finish", answer="готово")


def test_finish():
    state = run_agent("мета", scripted(LOOKUP, FINISH), traces_dir=None)
    assert (state.stop_reason, state.final_answer, state.actions_done) == ("finish", "готово", 1)


def test_stops_at_max_steps():
    state = run_agent("мета", lambda _: LOOKUP, max_steps=4, traces_dir=None)
    assert (state.stop_reason, state.step) == ("max_steps", 4)


def test_unknown_action_becomes_observation():
    state = run_agent("мета", scripted(make("drop_table"), FINISH), traces_dir=None)
    assert state.history[0]["observation"].startswith("ERROR")
    assert state.stop_reason == "finish"


def test_invalid_json_becomes_observation():
    state = run_agent("мета", scripted("не json", FINISH), traces_dir=None)
    assert state.history[0]["is_error"]
    assert state.stop_reason == "finish"


def test_stops_at_max_llm_calls():
    state = run_agent("мета", lambda _: LOOKUP, max_llm_calls=2, traces_dir=None)
    assert (state.stop_reason, state.llm_calls) == ("max_llm_calls", 2)


def test_api_error(monkeypatch):
    monkeypatch.setattr(config, "RETRY_DELAY_SECONDS", 0)

    def broken(_):
        raise ConnectionError("немає мережі")

    state = run_agent("мета", broken, traces_dir=None)
    assert (state.stop_reason, state.llm_calls) == ("api_error", config.API_RETRIES + 1)


def test_trace_is_saved(tmp_path):
    run_agent("мета", scripted(FINISH), traces_dir=str(tmp_path))
    trace = json.loads(next(tmp_path.glob("trace_*.json")).read_text(encoding="utf-8"))
    assert trace["stop_reason"] == "finish"
