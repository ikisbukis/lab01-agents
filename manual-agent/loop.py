"""Цикл агента: Observe -> Reason -> Act -> Evaluate."""

import time
from collections.abc import Callable

import config
from decision import decide
from dispatcher import dispatch
from observation import build_observation
from state import AgentState
from tracing import save_trace
from validator import DecisionError, parse_decision


def _ask_model(
    state: AgentState,
    observation: str,
    decide_fn: Callable[[str], str],
    max_llm_calls: int,
) -> str | None:
    """Виклик моделі з повторами. None означає, що треба зупинитись."""
    for attempt in range(config.API_RETRIES + 1):
        if state.llm_calls >= max_llm_calls:
            state.stop_reason = "max_llm_calls"
            return None
        state.llm_calls += 1
        try:
            return decide_fn(observation)
        except Exception as error:  # мережа, квота, помилка API
            print(f"[крок {state.step}] ЗБІЙ API (спроба {attempt + 1}): {error}")
            if attempt < config.API_RETRIES:
                time.sleep(config.RETRY_DELAY_SECONDS * (attempt + 1))
    state.stop_reason = "api_error"
    return None


def _record(state: AgentState, raw: str, decision: dict | None, observation: str, error: bool) -> None:
    state.history.append(
        {
            "step": state.step,
            "raw_decision": raw,
            "decision": decision,
            "observation": observation,
            "is_error": error,
        }
    )


def run_agent(
    goal: str,
    decide_fn: Callable[[str], str] = decide,
    max_steps: int = config.MAX_STEPS,
    max_actions: int = config.MAX_ACTIONS,
    max_llm_calls: int = config.MAX_LLM_CALLS,
    traces_dir: str | None = config.TRACES_DIR,
) -> AgentState:
    state = AgentState(goal=goal)

    while state.stop_reason is None:
        # Evaluate: чи можна робити ще один крок
        if state.step >= max_steps:
            state.stop_reason = "max_steps"
            break
        state.step += 1

        # Observe + Reason
        raw = _ask_model(state, build_observation(state), decide_fn, max_llm_calls)
        if raw is None:
            break
        try:
            decision = parse_decision(raw)
        except DecisionError as error:
            print(f"[крок {state.step}] ПОМИЛКА РІШЕННЯ: {error}")
            _record(state, raw, None, f"ERROR: {error}", True)
            continue

        action, arguments = decision["action"], decision["arguments"]
        if action == "finish":
            state.final_answer = arguments["answer"]
            state.stop_reason = "finish"
            print(f"[крок {state.step}] finish")
            _record(state, raw, decision, "Роботу завершено.", False)
            break

        # Act
        if state.actions_done >= max_actions:
            state.stop_reason = "max_actions"
            break
        result = dispatch(action, arguments)
        state.actions_done += 1
        print(f"[крок {state.step}] {action}({arguments}) -> {result}")
        _record(state, raw, decision, result, False)

    if traces_dir:
        print(f"Трасування: {save_trace(state, traces_dir)}")
    return state
