"""Ліміти та налаштування агента."""

import os

from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_STEPS = 6  # ітерації циклу, включно з помилковими рішеннями
MAX_ACTIONS = 5  # виконані дії середовища
MAX_LLM_CALLS = 10  # звернення до API разом із повторами
API_RETRIES = 2
RETRY_DELAY_SECONDS = 2.0
TRACES_DIR = "traces"
