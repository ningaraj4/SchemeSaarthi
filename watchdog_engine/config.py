from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from watchdog_engine.models import TargetConfig


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-IN,en;q=0.9",
}


def load_targets(path: Path) -> list[TargetConfig]:
    raw_targets = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_targets, list):
        raise ValueError(f"Expected a JSON array in {path}")
    return [TargetConfig.from_dict(item) for item in raw_targets]


def load_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}

    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}

    return json.loads(raw)


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

