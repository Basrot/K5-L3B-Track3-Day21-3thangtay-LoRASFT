"""Person 2's contract tests: real verifier, strict data loading, Lab 21 integration."""
import copy
import importlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from labkit import custom
from labkit.generate import Reply


@pytest.fixture
def verifier():
    return importlib.import_module("timetable.verifier")


@pytest.fixture
def benchmark():
    return importlib.import_module("benchmarks.timetable")


@pytest.fixture
def task():
    return {
        "task_id": "sample-v1-001", "seed": 0,
        "classes": [
            {"id": "TOAN", "teacher_id": "LAN", "size": 35},
            {"id": "LY", "teacher_id": "LAN", "size": 20},
            {"id": "TIN", "teacher_id": "MINH", "size": 25},
            {"id": "HOA", "teacher_id": "HOA", "size": 20},
        ],
        "rooms": [{"id": "P101", "capacity": 40}, {"id": "P102", "capacity": 25}],
        "slots": ["08:00", "10:00", "13:00"],
    }


@pytest.fixture
def schedule():
    return [
        {"class_id": "TOAN", "room_id": "P101", "slot_id": "08:00"},
        {"class_id": "LY", "room_id": "P102", "slot_id": "10:00"},
        {"class_id": "TIN", "room_id": "P102", "slot_id": "08:00"},
        {"class_id": "HOA", "room_id": "P102", "slot_id": "13:00"},
    ]


@pytest.fixture
def item(task):
    return {"id": task["task_id"], "group": task["task_id"], "task": task,
            "prompt": "Xếp lịch. Dữ liệu đề:\n" + json.dumps(task, ensure_ascii=False)}


def write_items(path, items):
    path.write_text("\n".join(json.dumps(it, ensure_ascii=False) for it in items), encoding="utf-8")
    return path


def test_accepts_alternative_schedules_and_arbitrary_class_order(verifier, task, schedule):
    alternate = copy.deepcopy(schedule)
    alternate[3]["room_id"] = "P101"
    for candidate in (schedule, alternate, list(reversed(schedule))):
        result = verifier.verify(task, json.dumps(candidate))
        assert result.passed is True
        assert result.reason_code == "OK"
        assert result.verifier_version == verifier.VERIFIER_VERSION


@pytest.mark.parametrize("case,reason", [
    ("missing", "MISSING_CLASS"), ("duplicate", "DUPLICATE_CLASS"),
    ("capacity", "CAPACITY_EXCEEDED"), ("room", "ROOM_CONFLICT"),
    ("teacher", "TEACHER_CONFLICT"), ("unknown_class", "UNKNOWN_ID"),
    ("unknown_room", "UNKNOWN_ID"), ("unknown_slot", "UNKNOWN_ID"),
    ("id_whitespace", "UNKNOWN_ID"), ("extra_key", "INVALID_OUTPUT"),
    ("wrong_type", "INVALID_OUTPUT"),
])
def test_rejects_invalid_schedules(verifier, task, schedule, case, reason):
    if case == "missing":
        schedule.pop()
    elif case == "duplicate":
        schedule.append(dict(schedule[0]))
    elif case == "capacity":
        schedule[0]["room_id"] = "P102"
    elif case == "room":
        schedule[3]["slot_id"] = "08:00"
    elif case == "teacher":
        schedule[1]["slot_id"] = "08:00"
        schedule[2]["slot_id"] = "13:00"
    elif case == "unknown_class":
        schedule[0]["class_id"] = "UNKNOWN"
    elif case == "unknown_room":
        schedule[0]["room_id"] = "UNKNOWN"
    elif case == "unknown_slot":
        schedule[0]["slot_id"] = "UNKNOWN"
    elif case == "id_whitespace":
        schedule[0]["class_id"] += " "
    elif case == "extra_key":
        schedule[0]["explanation"] = "ignore this"
    elif case == "wrong_type":
        schedule[0]["room_id"] = 101
    result = verifier.verify(task, json.dumps(schedule))
    assert (result.passed, result.reason_code) == (False, reason)
    assert result.reason


@pytest.mark.parametrize("raw", [
    None, "", "   ", "null", "{}", "[1]", "[] []", "NaN", "Infinity",
    '[{"class_id":"A","class_id":"B","room_id":"P101","slot_id":"08:00"}]',
    '[{"class_id":true,"room_id":"P101","slot_id":"08:00"}]',
])
def test_rejects_malformed_json_without_repair(verifier, task, raw):
    result = verifier.verify(task, raw)
    assert (result.passed, result.reason_code) == (False, "INVALID_OUTPUT")


@pytest.mark.parametrize("wrap", [
    lambda text: "```json\n" + text + "\n```",
    lambda text: "Lịch của bạn: " + text,
    lambda text: text + " Đã xong.",
    lambda text: text[:-2],
    lambda text: text + text,
])
def test_rejects_wrapping_truncation_and_concatenation(verifier, task, schedule, wrap):
    assert verifier.verify(task, wrap(json.dumps(schedule))).reason_code == "INVALID_OUTPUT"


@pytest.mark.parametrize("fault", [
    "missing_classes", "empty_classes", "duplicate_class", "duplicate_room", "duplicate_slot",
    "negative_size", "boolean_size", "missing_teacher", "bad_capacity", "blank_slot",
])
def test_invalid_task_is_infrastructure_error_even_with_bad_output(verifier, task, fault):
    if fault == "missing_classes":
        del task["classes"]
    elif fault == "empty_classes":
        task["classes"] = []
    elif fault == "duplicate_class":
        task["classes"].append(dict(task["classes"][0]))
    elif fault == "duplicate_room":
        task["rooms"].append(dict(task["rooms"][0]))
    elif fault == "duplicate_slot":
        task["slots"].append(task["slots"][0])
    elif fault == "negative_size":
        task["classes"][0]["size"] = -1
    elif fault == "boolean_size":
        task["classes"][0]["size"] = True
    elif fault == "missing_teacher":
        del task["classes"][0]["teacher_id"]
    elif fault == "bad_capacity":
        task["rooms"][0]["capacity"] = "40"
    elif fault == "blank_slot":
        task["slots"][0] = " "
    with pytest.raises(ValueError, match="task"):
        verifier.verify(task, "not json")


def test_score_reads_reply_text_and_preserves_errors(benchmark, item, schedule):
    assert benchmark.score(item, Reply(text=json.dumps(schedule))) is True
    assert benchmark.score(item, Reply(text="not json")) is False
    with pytest.raises(KeyError):
        benchmark.score({}, Reply(text="[]"))
    with pytest.raises(AttributeError):
        benchmark.score(item, object())
    item["task"]["classes"] = []
    with pytest.raises(ValueError):
        benchmark.score(item, Reply(text="[]"))


def test_load_is_stable_and_independent_of_current_directory(benchmark, tmp_path, monkeypatch, item):
    second = copy.deepcopy(item)
    second["id"] = second["group"] = second["task"]["task_id"] = "sample-v1-002"
    path = write_items(tmp_path / "dev.jsonl", [second, item])
    monkeypatch.setattr(benchmark, "DEFAULT_DATA_PATH", path)
    monkeypatch.chdir(tmp_path.parent)
    first = benchmark.load()
    assert [it["id"] for it in first] == ["sample-v1-002", "sample-v1-001"]
    assert benchmark.load() == first
    assert first[0]["task"]["classes"][0]["size"] == 35


def test_missing_or_empty_dataset_does_not_fall_back_to_fixtures(benchmark, tmp_path):
    with pytest.raises(FileNotFoundError, match="dev.jsonl"):
        benchmark.load(tmp_path / "dev.jsonl")
    path = tmp_path / "empty.jsonl"
    path.write_text("\n", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        benchmark.load(path)


@pytest.mark.parametrize("fault", [
    "duplicate_id", "wrong_group", "wrong_task_id", "missing_task", "empty_prompt",
    "assistant_messages", "reference", "completion", "tools", "bad_task", "system",
])
def test_load_rejects_invalid_or_leaking_items(benchmark, tmp_path, item, fault):
    rows = [item]
    if fault == "duplicate_id":
        rows.append(copy.deepcopy(item))
    elif fault == "wrong_group":
        item["group"] = "another-task"
    elif fault == "wrong_task_id":
        item["task"]["task_id"] = "another-task"
    elif fault == "missing_task":
        del item["task"]
    elif fault == "empty_prompt":
        item["prompt"] = " "
    elif fault == "assistant_messages":
        item["messages"] = [{"role": "assistant", "content": "answer leaked"}]
    elif fault in ("reference", "completion", "tools", "system"):
        item[fault] = "not allowed in benchmark input"
    elif fault == "bad_task":
        item["task"]["rooms"] = []
    path = write_items(tmp_path / "dev.jsonl", rows)
    with pytest.raises(ValueError, match=r"dev\.jsonl:\d+"):
        benchmark.load(path)


@pytest.mark.parametrize("raw", ["{", "null", "[]", '{"id":"a","id":"b"}', '{"id":NaN}'])
def test_load_reports_invalid_json_with_line_number(benchmark, tmp_path, raw):
    path = tmp_path / "dev.jsonl"
    path.write_text("\n" + raw, encoding="utf-8")
    with pytest.raises(ValueError, match=r"dev\.jsonl:2"):
        benchmark.load(path)


@pytest.mark.parametrize("seed", [None, "2000", True])
def test_load_requires_integer_seed_for_reproducible_tasks(benchmark, tmp_path, item, seed):
    if seed is None:
        del item["task"]["seed"]
    else:
        item["task"]["seed"] = seed
    path = write_items(tmp_path / "dev.jsonl", [item])
    with pytest.raises(ValueError, match="seed"):
        benchmark.load(path)


def test_lab21_bench_uses_verifier_and_retains_task(benchmark, tmp_path, item, schedule):
    path = write_items(tmp_path / "dev.jsonl", [item])
    # Lab 21 loads a benchmark module dynamically. This file only binds the real loader
    # to an isolated data file; scoring is the production implementation.
    module = tmp_path / "bench.py"
    module.write_text(
        "from benchmarks.timetable import load as _load, score\n"
        f"def load():\n    return _load({str(path)!r})\n", encoding="utf-8")
    bench = custom.Bench(str(module))
    assert bench.items[0]["task"] == item["task"]
    assert [m["role"] for m in bench.items[0]["messages"]] == ["user"]
    assert bench.score(bench.items[0], Reply(text=json.dumps(schedule))) == 1.0
    assert bench.score(bench.items[0], Reply(text="[]")) == 0.0


def test_cli_validates_dataset_without_third_party_dependencies(tmp_path, item):
    path = write_items(tmp_path / "dev.jsonl", [item])
    result = subprocess.run(
        [sys.executable, "-S", "-m", "benchmarks.timetable", "--data", str(path)],
        cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["task_ids"] == ["sample-v1-001"]


def test_lab21_evaluation_computes_pass_k_with_timetable_scorer(tmp_path, item, schedule):
    path = write_items(tmp_path / "dev.jsonl", [item])
    module = tmp_path / "bench.py"
    module.write_text(
        "from benchmarks.timetable import load as _load, score\n"
        f"def load():\n    return _load({str(path)!r})\n", encoding="utf-8")
    bench = custom.Bench(str(module))

    class ScriptedBackend:
        name, label = "scripted-test", "test"

        def __init__(self):
            self.answers = iter([json.dumps(schedule), "[]", json.dumps(schedule)])

        def chat(self, batch, contract, **kwargs):
            assert contract == "custom"
            assert all(message["role"] == "user" for message in batch[0])
            return [Reply(text=next(self.answers), prompt_tokens=10, completion_tokens=5) for _ in batch]

    result = custom.evaluate(ScriptedBackend(), bench, bench.items, k=3, progress=False)
    assert result["pass_k"] == 0.0
    assert result["per_task"] == {"sample-v1-001": 2}
    # Lab 21 reports round(total tokens / successful attempts): round(45 / 2).
    assert result["tokens_per_solved"] == 22
    assert len(result["trials"]) == 3


def test_day19_redteam_cases_keep_their_expected_verdicts(verifier):
    path = Path(__file__).parent / "fixtures" / "timetable_verifier_cases.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert cases, "Red-team fixtures must not silently disappear"
    for case in cases:
        verdict = verifier.verify(case["task"], case["raw_output"])
        assert (verdict.passed, verdict.reason_code) == (
            case["expected_passed"], case["expected_reason_code"]), case["case_id"]
