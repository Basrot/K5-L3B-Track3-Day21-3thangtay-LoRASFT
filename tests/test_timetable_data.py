import copy
import json

import pytest

from timetable.tasks import make_task_with_reference, render_prompt
from tools.prepare_timetable import (
    assert_disjoint_splits,
    build_dev_record,
    build_training_record,
    dedupe_pilot_rows,
    task_fingerprint,
)


def test_seed_reproduces_task_reference_and_prompt():
    first = make_task_with_reference(1042)
    second = make_task_with_reference(1042)
    assert first == second
    assert render_prompt(first[0]) == render_prompt(second[0])


def test_task_fingerprint_ignores_seed_id_and_record_order():
    task, _ = make_task_with_reference(1042)
    variant = copy.deepcopy(task)
    variant["seed"] = 9999
    variant["task_id"] = "different-id"
    variant["classes"].reverse()
    variant["rooms"].reverse()
    assert task_fingerprint(task) == task_fingerprint(variant)


def test_pilot_dedupe_uses_unordered_schedule_by_class_id():
    task, schedule = make_task_with_reference(2)
    raw = json.dumps(schedule)
    rows = [
        {"task": task, "raw_output": raw, "run_id": "a"},
        {"task": task, "raw_output": json.dumps(list(reversed(schedule))), "run_id": "b"},
    ]
    unique, report = dedupe_pilot_rows(rows)
    assert len(unique) == 1
    assert report["duplicates"] == 1


def test_split_guard_rejects_shared_group_and_fingerprint():
    train = [{"group": "same", "fingerprint": "fp-a"}]
    dev = [{"group": "same", "fingerprint": "fp-b"}]
    with pytest.raises(ValueError, match="group"):
        assert_disjoint_splits(train, dev)
    dev[0]["group"] = "different"
    dev[0]["fingerprint"] = "fp-a"
    with pytest.raises(ValueError, match="fingerprint"):
        assert_disjoint_splits(train, dev)


def test_training_and_dev_records_follow_data_contract():
    task, schedule = make_task_with_reference(1042)
    raw = json.dumps(schedule)
    train = build_training_record(task, raw, source="algorithm_reference", verifier_version="test")
    dev = build_dev_record(task)
    assert train["group"] == task["task_id"]
    assert train["messages"] == [
        {"role": "user", "content": render_prompt(task)},
        {"role": "assistant", "content": raw},
    ]
    assert train["source"] == "algorithm_reference"
    assert train["verifier_version"] == "test"
    assert dev["id"] == dev["group"] == task["task_id"]
    assert dev["task"] == task
    assert dev["prompt"] == render_prompt(task)
    assert "messages" not in dev

def test_pilot_dedupe_report_counts_generator_input_before_limit():
    rows = []
    for seed in range(5, 9):
        task, schedule = make_task_with_reference(seed)
        rows.append({"task": task, "raw_output": json.dumps(schedule), "run_id": str(seed)})
    unique, report = dedupe_pilot_rows(iter(rows), max_rows=3)
    assert len(unique) == 3
    assert report["read"] == 4
    assert report["unique_pairs"] == 4

def test_pilot_rows_matching_dev_are_removed_and_reported():
    from tools.prepare_timetable import exclude_dev_overlaps
    task, schedule = make_task_with_reference(42)
    pilot = build_training_record(task, json.dumps(schedule), source="pilot_model", verifier_version="test")
    kept, dropped = exclude_dev_overlaps([pilot], [build_dev_record(task)])
    assert kept == []
    assert dropped == 1


def test_reference_generation_stops_when_verifier_rejects():
    from types import SimpleNamespace
    from tools.prepare_timetable import generate_references
    reject = lambda task, raw: SimpleNamespace(passed=False, reason_code="INVALID", reason="bad reference")
    with pytest.raises(RuntimeError, match="failed verifier"):
        generate_references(1000, 1, reject, set(), "algorithm_reference")


def test_calibration_duplicate_seeds_are_recorded(monkeypatch):
    from types import SimpleNamespace
    import timetable.tasks as tasks
    from tools.prepare_timetable import _generate_calibration
    original = tasks.make_task_with_reference
    repeated_task = original(3000)
    def with_duplicate(seed, *, n_classes=4):
        if seed == 3001:
            return repeated_task
        return original(seed, n_classes=n_classes)
    monkeypatch.setattr(tasks, "make_task_with_reference", with_duplicate)
    accept = lambda task, raw: SimpleNamespace(passed=True, verifier_version="test")
    rows, fingerprints, report = _generate_calibration(3000, 2, accept, set())
    assert [row["seed"] for row in rows] == [3000, 3002]
    assert report["duplicate_seeds_replaced"] == [3001]
    assert len(fingerprints) == 2


def test_preparation_checks_references_with_integrated_verifier_when_available():
    verifier = pytest.importorskip("timetable.verifier")
    task, schedule = make_task_with_reference(1042)
    assert verifier.verify(task, json.dumps(schedule)).passed
