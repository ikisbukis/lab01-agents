"""One-shot і власний агент на 5 запитах.

Запуск з теки manual-agent: uv run python ../experiment/run_experiment.py [--repeats 3]
"""

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "manual-agent"))

from decision import USAGE, one_shot_answer  # noqa: E402
from loop import run_agent  # noqa: E402


def measure(system: str, query: str) -> dict:
    tokens, start = USAGE["tokens"], time.perf_counter()
    try:
        if system == "one-shot":
            result = {"answer": one_shot_answer(query), "llm_calls": 1, "actions": 0}
        else:
            state = run_agent(query, traces_dir=str(HERE.parent / "manual-agent" / "traces"))
            result = {
                "answer": state.final_answer,
                "llm_calls": state.llm_calls,
                "actions": state.actions_done,
                "stop_reason": state.stop_reason,
                "trajectory": [r["decision"] for r in state.history],
            }
    except Exception as error:
        result = {"error": str(error)}
    result["seconds"] = round(time.perf_counter() - start, 2)
    result["tokens"] = USAGE["tokens"] - tokens
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--pause", type=float, default=5, help="пауза між запусками, с")
    args = parser.parse_args()
    queries = json.loads((HERE / "queries.json").read_text(encoding="utf-8"))
    output = HERE / "results_manual.json"
    rows = []
    for repeat in range(1, args.repeats + 1):
        for item in queries:
            for system in ("one-shot", "manual"):
                print(f"\n=== {item['type']} / {system} / запуск {repeat}")
                rows.append({**item, "system": system, "repeat": repeat, **measure(system, item["query"])})
                output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
                time.sleep(args.pause)
    print(f"\nГотово: {output}")


if __name__ == "__main__":
    main()
