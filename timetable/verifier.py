"""Strict scheduling verifier adapted from the team's Day 19 verifier.

Source: Basrot/K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab,
commit dbe2bf1e57e4ba470687d02c555d5aeec40640e7, src/verifier.py (1.0.0).
1.1.0 is standalone and validates task data before scoring model output.
Malformed tasks raise ValueError; invalid model answers return a failed Verdict.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any

VERIFIER_VERSION = "1.1.0"
REQUIRED_FIELDS = frozenset({"class_id", "room_id", "slot_id"})


@dataclass(frozen=True)
class Verdict:
    passed: bool
    reason_code: str
    reason: str
    verifier_version: str = VERIFIER_VERSION


def _fail(reason_code: str, reason: str) -> Verdict:
    return Verdict(False, reason_code, reason)


def _get_field(obj: Any, name: str) -> Any:
    try:
        return obj[name] if isinstance(obj, dict) else getattr(obj, name)
    except (KeyError, AttributeError, TypeError) as exc:
        raise ValueError(f"Invalid task: missing field {name!r}") from exc


def _string(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Invalid task: {field} must be a non-empty string")


def validate_task(task: Any) -> None:
    """Reject malformed infrastructure data instead of assigning a model FAIL.

    Supports the dictionary records used by Day 19/21 and attribute-based records.
    This checks structure, not solvability or the presence of a reference answer.
    """
    for collection, fields in (("classes", ("id", "teacher_id")), ("rooms", ("id",))):
        entries = _get_field(task, collection)
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"Invalid task: {collection} must be a non-empty list")
        seen = set()
        for entry in entries:
            for field in fields:
                _string(_get_field(entry, field), f"{collection}.{field}")
            rid = _get_field(entry, "id")
            if rid in seen:
                raise ValueError(f"Invalid task: duplicate {collection} id {rid!r}")
            seen.add(rid)
            numeric = "size" if collection == "classes" else "capacity"
            value = _get_field(entry, numeric)
            if type(value) is not int or value <= 0:
                raise ValueError(f"Invalid task: {collection}.{numeric} must be a positive integer")
    slots = _get_field(task, "slots")
    if not isinstance(slots, list) or not slots:
        raise ValueError("Invalid task: slots must be a non-empty list")
    for slot in slots:
        _string(slot, "slots")
    if len(set(slots)) != len(slots):
        raise ValueError("Invalid task: duplicate slots")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"Invalid JSON constant: {value}")


def _parse_schedule(raw_output: Any) -> tuple[list[dict[str, str]] | None, Verdict | None]:
    if not isinstance(raw_output, str) or not raw_output.strip():
        return None, _fail("INVALID_OUTPUT", "Output must be a non-empty JSON string.")
    try:
        parsed = json.loads(raw_output, object_pairs_hook=_reject_duplicate_keys,
                            parse_constant=_reject_constant)
    except (ValueError, RecursionError) as exc:
        return None, _fail("INVALID_OUTPUT", f"Invalid JSON output: {exc}")
    if not isinstance(parsed, list):
        return None, _fail("INVALID_OUTPUT", "Top-level JSON value must be an array.")
    for idx, entry in enumerate(parsed):
        if not isinstance(entry, dict) or set(entry) != REQUIRED_FIELDS:
            return None, _fail("INVALID_OUTPUT", f"Item {idx} must have exactly {sorted(REQUIRED_FIELDS)}.")
        if any(not isinstance(entry[field], str) for field in REQUIRED_FIELDS):
            return None, _fail("INVALID_OUTPUT", f"Item {idx} fields must be strings.")
    return parsed, None


def verify(task: Any, raw_output: Any) -> Verdict:
    """Accept any complete schedule satisfying the four Day 19 constraints."""
    validate_task(task)
    schedule, error = _parse_schedule(raw_output)
    if error is not None:
        return error
    assert schedule is not None
    classes = {_get_field(cls, "id"): cls for cls in _get_field(task, "classes")}
    rooms = {_get_field(room, "id"): _get_field(room, "capacity") for room in _get_field(task, "rooms")}
    slots = set(_get_field(task, "slots"))

    for idx, item in enumerate(schedule):
        for field, allowed in (("class_id", classes), ("room_id", rooms), ("slot_id", slots)):
            if item[field] not in allowed:
                return _fail("UNKNOWN_ID", f"Item {idx} has unknown {field} {item[field]!r}.")
    seen = set()
    for item in schedule:
        class_id = item["class_id"]
        if class_id in seen:
            return _fail("DUPLICATE_CLASS", f"Class {class_id!r} appears more than once.")
        seen.add(class_id)
    missing = sorted(set(classes) - seen)
    if missing:
        return _fail("MISSING_CLASS", f"Missing class(es): {', '.join(missing)}.")

    room_slots, teacher_slots = set(), set()
    for item in schedule:
        class_id, room_id, slot_id = (item[field] for field in ("class_id", "room_id", "slot_id"))
        cls = classes[class_id]
        if _get_field(cls, "size") > rooms[room_id]:
            return _fail("CAPACITY_EXCEEDED", f"Class {class_id!r} exceeds room {room_id!r} capacity.")
        if (room_id, slot_id) in room_slots:
            return _fail("ROOM_CONFLICT", f"Room {room_id!r} is assigned twice at {slot_id!r}.")
        room_slots.add((room_id, slot_id))
        teacher_id = _get_field(cls, "teacher_id")
        if (teacher_id, slot_id) in teacher_slots:
            return _fail("TEACHER_CONFLICT", f"Teacher {teacher_id!r} is assigned twice at {slot_id!r}.")
        teacher_slots.add((teacher_id, slot_id))
    return Verdict(True, "OK", "All scheduling constraints satisfied.")
