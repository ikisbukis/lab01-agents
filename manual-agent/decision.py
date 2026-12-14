"""Компонент прийняття рішень і базова лінія one-shot на Gemini API."""

import os

import config

SYSTEM_INSTRUCTION = """Ти компонент прийняття рішень агента про рівні ізоляції SQL.
Поверни РІВНО ОДИН JSON-об'єкт без пояснень навколо:
{"action": "...", "arguments": {...}, "decision_summary": "коротко, чому"}

Дозволені дії:
- lookup_isolation_level, arguments {"level": "..."}
  (read_uncommitted, read_committed, repeatable_read, serializable)
- lookup_anomaly, arguments {"anomaly": "..."}
  (dirty_read, non_repeatable_read, phantom_read)
- finish, arguments {"answer": "відповідь користувачу його мовою"}

Правила:
1. Факти бери лише зі спостережень, а не з власної пам'яті.
2. Перед відповіддю зроби пошук для кожного об'єкта із запиту.
3. Якщо отримано NOT_FOUND, не вигадуй: чесно скажи, що даних немає.
4. Якщо запит не про рівні ізоляції чи аномалії, одразу finish із відмовою.
5. Не повторюй уже виконану дію.
6. Якщо бачиш ERROR, виправ рішення.
"""

ONESHOT_INSTRUCTION = "Відповідай на запитання користувача його мовою, точно і стисло."

# Накопичена кількість токенів (для таблиці експерименту)
USAGE = {"tokens": 0}

_client = None


def _generate(contents: str, instruction: str, **options) -> str:
    global _client
    from google import genai
    from google.genai import types

    if _client is None:
        if not os.getenv("GEMINI_API_KEY"):
            raise RuntimeError("Немає GEMINI_API_KEY: створіть файл .env з .env.example")
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = _client.models.generate_content(
        model=config.MODEL,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=instruction, **options),
    )
    if response.usage_metadata:
        USAGE["tokens"] += response.usage_metadata.total_token_count or 0
    return response.text or ""


def decide(observation: str) -> str:
    """Повертає сире рішення моделі (очікується JSON)."""
    return _generate(
        observation,
        SYSTEM_INSTRUCTION,
        response_mime_type="application/json",
        temperature=0,
    )


def one_shot_answer(query: str) -> str:
    """Базова лінія: один виклик LLM без середовища і циклу."""
    return _generate(query, ONESHOT_INSTRUCTION)
