"""Single-turn timetable benchmark for Lab 21 HF and GGUF evaluation.

The default data file is supplied by Person 1, never generated or substituted here.
Run from the repository: python -m benchmarks.timetable [--data path/to/dev.jsonl]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from timetable.verifier import VERIFIER_VERSION, validate_task, verify

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "timetable" / "dev.jsonl"
FORBIDDEN_FIELDS = frozenset({"messages", "reference", "completion", "output", "tools", "system"})


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def _validate_item(item: dict) -> None:
    if not isinstance(item, dict):
        raise ValueError("benchmark item must be an object")
    for key in ("id", "group", "prompt"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError(f"{key} must be a non-empty string")
    forbidden = FORBIDDEN_FIELDS.intersection(item)
    if forbidden:
        raise ValueError(f"benchmark input cannot include {sorted(forbidden)}; use prompt and task only")
    task = item.get("task")
    if not isinstance(task, dict):
        raise ValueError("task must be an object")
    validate_task(task)
    if type(task.get("seed")) is not int:
        raise ValueError("task.seed must be an integer for reproducibility")
    if item["id"] != task.get("task_id") or item["group"] != task.get("task_id"):
        raise ValueError("id and group must equal task.task_id")


def load(path: str | Path | None = None) -> list[dict]:
    """Read stable, validated dev items; fail loudly on missing or corrupt data."""
    path = Path(path) if path is not None else DEFAULT_DATA_PATH
    if not path.is_file():
        raise FileNotFoundError(f"{path}: missing benchmark data; Person 1 must provide data/timetable/dev.jsonl")
    items, ids = [], set()
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line, object_pairs_hook=_unique_keys, parse_constant=_invalid_constant)
                _validate_item(item)
                if item["id"] in ids:
                    raise ValueError(f"duplicate item id {item['id']!r}")
            except (ValueError, RecursionError) as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            ids.add(item["id"])
            items.append(item)
    if not items:
        raise ValueError(f"{path}: empty benchmark")
    return items


def score(item: dict, reply) -> bool:
    """Score raw Reply.text without repairing JSON or suppressing infrastructure errors."""
    return verify(item["task"], reply.text).passed


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate timetable dev data without downloading a model")
    parser.add_argument("--data", type=Path, help="defaults to data/timetable/dev.jsonl in this repository")
    args = parser.parse_args()
    items = load(args.data)
    print(json.dumps({"items": len(items), "task_ids": [item["id"] for item in items],
                      "verifier_version": VERIFIER_VERSION}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
