"""Запис траєкторії запуску у traces/*.json."""

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from state import AgentState


def save_trace(state: AgentState, directory: str | Path) -> Path:
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"trace_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    path.write_text(
        json.dumps(asdict(state), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return path
