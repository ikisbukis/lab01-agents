"""Запуск: uv run python main.py "запит" [--mode oneshot] [--max-steps N]."""

import argparse

import config
from decision import one_shot_answer
from loop import run_agent


def main() -> None:
    parser = argparse.ArgumentParser(description="Агент про рівні ізоляції SQL")
    parser.add_argument("query", help="запит користувача")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    parser.add_argument("--max-steps", type=int, default=config.MAX_STEPS)
    args = parser.parse_args()

    if args.mode == "oneshot":
        print(one_shot_answer(args.query))
        return

    state = run_agent(args.query, max_steps=args.max_steps)
    print(f"\nstop_reason = {state.stop_reason}")
    print(f"кроків: {state.step}, викликів LLM: {state.llm_calls}, дій: {state.actions_done}")
    print(f"\nВІДПОВІДЬ: {state.final_answer or '(немає: агент зупинився без finish)'}")


if __name__ == "__main__":
    main()
