"""ADK-агент на 5 запитах.

Запуск з теки adk-agent: uv run python ../experiment/run_experiment_adk.py [--repeats 3]
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adk-agent"))

from google.adk.runners import InMemoryRunner  # noqa: E402
from google.genai import types  # noqa: E402

from app.agent import root_agent  # noqa: E402


async def measure(query: str) -> dict:
    runner = InMemoryRunner(agent=root_agent, app_name="experiment")
    session = await runner.session_service.create_session(app_name="experiment", user_id="student")
    message = types.Content(role="user", parts=[types.Part(text=query)])
    answer, llm_calls, tokens, trajectory = "", 0, 0, []
    start = time.perf_counter()
    try:
        async for event in runner.run_async(user_id="student", session_id=session.id, new_message=message):
            if event.usage_metadata:  # одна відповідь моделі
                llm_calls += 1
                tokens += event.usage_metadata.total_token_count or 0
            for call in event.get_function_calls():
                trajectory.append({"action": call.name, "arguments": dict(call.args or {})})
            if event.is_final_response() and event.content and event.content.parts:
                answer = "".join(part.text or "" for part in event.content.parts)
        result = {"answer": answer}
    except Exception as error:
        result = {"error": str(error)}
    result.update(
        llm_calls=llm_calls,
        actions=len(trajectory),
        trajectory=trajectory,
        tokens=tokens,
        seconds=round(time.perf_counter() - start, 2),
    )
    return result


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--pause", type=float, default=5, help="пауза між запусками, с")
    args = parser.parse_args()
    queries = json.loads((HERE / "queries.json").read_text(encoding="utf-8"))
    output = HERE / "results_adk.json"
    rows = []
    for repeat in range(1, args.repeats + 1):
        for item in queries:
            print(f"=== {item['type']} / ADK / запуск {repeat}")
            row = {**item, "system": "adk", "repeat": repeat, **await measure(item["query"])}
            print(row.get("answer") or row.get("error"))
            rows.append(row)
            output.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
            await asyncio.sleep(args.pause)
    print(f"\nГотово: {output}")


if __name__ == "__main__":
    asyncio.run(main())
