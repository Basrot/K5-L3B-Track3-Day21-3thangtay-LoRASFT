"""Prepare deterministic timetable SFT and held-out data for Lab 21."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_VERSION = "0.1.0"
SOURCE_REPO = "K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab"
SOURCE_COMMIT = "0c58075535902e9e0394c823f26c6d74db6ab604"


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def task_fingerprint(task: dict[str, Any]) -> str:
    """Hash only public task content, independent of IDs and array order."""
    public = {
        "classes": sorted(task["classes"], key=lambda row: row["id"]),
        "rooms": sorted(task["rooms"], key=lambda row: row["id"]),
        "slots": sorted(task["slots"]),
    }
    return hashlib.sha256(canonical_json(public).encode("utf-8")).hexdigest()


def schedule_fingerprint(raw_output: str) -> str:
    schedule = json.loads(raw_output)
    if not isinstance(schedule, list) or any(not isinstance(row, dict) for row in schedule):
        raise ValueError("schedule must be a JSON array of objects")
    canonical = sorted((dict(row) for row in schedule), key=lambda row: row.get("class_id", ""))
    return hashlib.sha256(canonical_json(canonical).encode("utf-8")).hexdigest()


def dedupe_pilot_rows(rows: Iterable[dict[str, Any]], max_rows: int = 3) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Keep the first row for each normalized task/answer pair."""
    if max_rows < 0:
        raise ValueError("max_rows must be non-negative")
    seen: set[tuple[str, str]] = set()
    unique: list[dict[str, Any]] = []
    duplicates = 0
    read = 0
    for row in rows:
        read += 1
        task = row["task"]
        raw = row["raw_output"]
        key = (task_fingerprint(task), schedule_fingerprint(raw))
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        if len(unique) < max_rows:
            unique.append(row)
    return unique, {"read": read,
                    "unique_pairs": len(seen), "duplicates": duplicates, "kept": len(unique)}


def _row_fingerprint(row: dict[str, Any]) -> str:
    return row.get("fingerprint") or task_fingerprint(row["task"])


def assert_disjoint_splits(train_rows: list[dict[str, Any]], dev_rows: list[dict[str, Any]]) -> None:
    train_groups = {str(row["group"]) for row in train_rows}
    dev_groups = {str(row["group"]) for row in dev_rows}
    shared_groups = train_groups & dev_groups
    if shared_groups:
        raise ValueError(f"train/dev group overlap: {sorted(shared_groups)[:3]}")
    train_fingerprints = {_row_fingerprint(row) for row in train_rows}
    dev_fingerprints = {_row_fingerprint(row) for row in dev_rows}
    shared_fingerprints = train_fingerprints & dev_fingerprints
    if shared_fingerprints:
        raise ValueError(f"train/dev fingerprint overlap: {sorted(shared_fingerprints)[:3]}")


def _render_prompt(task: dict[str, Any]) -> str:
    from timetable.tasks import render_prompt
    return render_prompt(task)


def build_training_record(
    task: dict[str, Any],
    raw_output: str,
    *,
    source: str,
    verifier_version: str,
    metadata: dict[str, Any] | None = None,
    record_id: str | None = None,
) -> dict[str, Any]:
    prompt = _render_prompt(task)
    record: dict[str, Any] = {
        "id": record_id or f"algorithm:{task['task_id']}",
        "group": task["task_id"],
        "messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": raw_output},
        ],
        "task": task,
        "source": source,
        "seed": task["seed"],
        "verifier_version": verifier_version,
        "fingerprint": task_fingerprint(task),
    }
    if metadata:
        for key in ("run_id", "model", "settings"):
            if key in metadata:
                record[key] = metadata[key]
    return record


def build_dev_record(task: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": task["task_id"],
        "group": task["task_id"],
        "task": task,
        "prompt": _render_prompt(task),
        "seed": task["seed"],
        "fingerprint": task_fingerprint(task),
    }


def _check(verifier: Callable[[dict[str, Any], str], Any], task: dict[str, Any], raw: str, label: str) -> str:
    verdict = verifier(task, raw)
    if not getattr(verdict, "passed", False):
        code = getattr(verdict, "reason_code", "FAIL")
        reason = getattr(verdict, "reason", "reference did not pass")
        raise RuntimeError(f"{label} failed verifier ({code}): {reason}")
    return str(getattr(verdict, "verifier_version", "unknown"))


def _jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8", newline="\n")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: invalid JSON: {exc.msg}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{line_no}: expected a JSON object")
        rows.append(row)
    return rows


def generate_references(start_seed: int, count: int, verifier: Callable, blocked: set[str], source: str):
    from timetable.tasks import make_task_with_reference

    rows: list[dict[str, Any]] = []
    used: set[str] = set()
    seed_log: list[int] = []
    duplicate_seeds: list[int] = []
    offset = 0
    while len(rows) < count:
        seed = start_seed + offset
        offset += 1
        task, schedule = make_task_with_reference(seed)
        fingerprint = task_fingerprint(task)
        if fingerprint in blocked or fingerprint in used:
            duplicate_seeds.append(seed)
            continue
        raw = json.dumps(schedule, ensure_ascii=False, separators=(",", ":"))
        version = _check(verifier, task, raw, f"reference seed={seed}")
        rows.append(build_training_record(task, raw, source=source, verifier_version=version))
        used.add(fingerprint)
        seed_log.append(seed)
    return rows, used, {"requested": count, "selected": len(rows), "seeds": seed_log,
                        "duplicate_seeds_replaced": duplicate_seeds,
                        "candidates_examined": offset}


def _generate_dev(start_seed: int, count: int, verifier: Callable, blocked: set[str]):
    from timetable.tasks import make_task_with_reference

    rows: list[dict[str, Any]] = []
    used: set[str] = set()
    seeds: list[int] = []
    duplicate_seeds: list[int] = []
    offset = 0
    while len(rows) < count:
        seed = start_seed + offset
        offset += 1
        task, reference = make_task_with_reference(seed)
        fingerprint = task_fingerprint(task)
        if fingerprint in blocked or fingerprint in used:
            duplicate_seeds.append(seed)
            continue
        raw = json.dumps(reference, ensure_ascii=False, separators=(",", ":"))
        _check(verifier, task, raw, f"dev validity reference seed={seed}")
        rows.append(build_dev_record(task))
        used.add(fingerprint)
        seeds.append(seed)
    return rows, used, {"requested": count, "selected": len(rows), "seeds": seeds,
                        "duplicate_seeds_replaced": duplicate_seeds,
                        "candidates_examined": offset}


def _generate_calibration(start_seed: int, count: int, verifier: Callable, blocked: set[str]):
    from timetable.tasks import make_task_with_reference

    rows: list[dict[str, Any]] = []
    used: set[str] = set()
    seeds: list[int] = []
    duplicate_seeds: list[int] = []
    offset = 0
    while len(rows) < count:
        seed = start_seed + offset
        offset += 1
        task, reference = make_task_with_reference(seed)
        fingerprint = task_fingerprint(task)
        if fingerprint in blocked or fingerprint in used:
            duplicate_seeds.append(seed)
            continue
        raw = json.dumps(reference, ensure_ascii=False, separators=(",", ":"))
        _check(verifier, task, raw, f"calibration validity reference seed={seed}")
        rows.append(build_dev_record(task))
        used.add(fingerprint)
        seeds.append(seed)
    return rows, used, {"requested": count, "selected": len(rows), "seeds": seeds,
                        "duplicate_seeds_replaced": duplicate_seeds,
                        "candidates_examined": offset}


def _load_valid_pilot(path: Path | None, verifier: Callable, version_fallback: str):
    if path is None or not path.exists():
        return [], {"read": 0, "passed_verifier": 0, "failed_verifier": 0,
                    "duplicates": 0, "kept": 0, "dev_overlap_dropped": 0, "source_file": None}
    rows = _read_jsonl(path)
    passed: list[dict[str, Any]] = []
    failed = 0
    for index, row in enumerate(rows, 1):
        task, raw = row.get("task"), row.get("raw_output")
        if not isinstance(task, dict) or not isinstance(raw, str):
            raise ValueError(f"{path}:{index}: pilot row needs task and raw_output")
        verdict = verifier(task, raw)
        if not getattr(verdict, "passed", False):
            failed += 1
            continue
        metadata = {key: row[key] for key in ("run_id", "model", "settings") if key in row}
        passed.append({"task": task, "raw_output": raw, "metadata": metadata,
                       "verifier_version": str(getattr(verdict, "verifier_version", version_fallback))})
    selected, dedupe = dedupe_pilot_rows(passed, max_rows=3)
    output = [build_training_record(row["task"], row["raw_output"], source="pilot_model",
                                    verifier_version=row["verifier_version"],
                                    metadata=row["metadata"],
                                    record_id=f"pilot:{row['metadata'].get('run_id', i)}")
              for i, row in enumerate(selected, 1)]
    return output, {"read": len(rows), "passed_verifier": len(passed),
                    "failed_verifier": failed, "duplicates": dedupe["duplicates"],
                    "unique_pairs": dedupe["unique_pairs"], "kept": len(output),
                    "dev_overlap_dropped": 0, "source_file": path.name}


def exclude_dev_overlaps(pilot_rows: list[dict[str, Any]], dev_rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    dev_fingerprints = {_row_fingerprint(row) for row in dev_rows}
    kept = [row for row in pilot_rows if _row_fingerprint(row) not in dev_fingerprints]
    return kept, len(pilot_rows) - len(kept)


def _distribution(train_rows: list[dict[str, Any]], dev_rows: list[dict[str, Any]]) -> dict[str, Any]:
    tasks = [row["task"] for row in train_rows + dev_rows]
    sizes = [cls["size"] for task in tasks for cls in task["classes"]]
    capacities = [room["capacity"] for task in tasks for room in task["rooms"]]
    teacher_counts = [len({cls["teacher_id"] for cls in task["classes"]}) for task in tasks]
    shared_teacher_pairs = 0
    capacity_critical_classes = 0
    for task in tasks:
        teachers = Counter(cls["teacher_id"] for cls in task["classes"])
        shared_teacher_pairs += sum(count * (count - 1) // 2 for count in teachers.values())
        smallest_room = min(room["capacity"] for room in task["rooms"])
        capacity_critical_classes += sum(cls["size"] > smallest_room for cls in task["classes"])
    return {
        "tasks_in_train_and_dev": len(tasks),
        "class_size": {"min": min(sizes), "max": max(sizes), "mean": round(sum(sizes) / len(sizes), 3)},
        "room_capacity_values": dict(sorted(Counter(capacities).items())),
        "unique_teachers_per_task": dict(sorted(Counter(teacher_counts).items())),
        "classes_larger_than_smallest_room": capacity_critical_classes,
        "same_teacher_class_pairs_per_task_total": shared_teacher_pairs,
        "reference_schedules_passing": sum(row.get("source") == "algorithm_reference" for row in train_rows),
        "scope_note": "Potential pressure indicators describe this generator; reference schedules have zero verified conflicts.",
    }


def prepare_dataset(*, out: Path, verifier: Callable, verifier_version: str,
                    train_count: int = 300, dev_count: int = 60, calibration_count: int = 10,
                    train_seed: int = 1000, dev_seed: int = 2000, calibration_seed: int = 3000,
                    pilot_path: Path | None = None,
                    verifier_source: str = "timetable.verifier.verify") -> dict[str, Any]:
    if min(train_count, dev_count, calibration_count) < 0:
        raise ValueError("row counts must be non-negative")
    out.mkdir(parents=True, exist_ok=True)
    train, train_fp, train_generation = generate_references(
        train_seed, train_count, verifier, set(), "algorithm_reference")
    dev, dev_fp, dev_generation = _generate_dev(dev_seed, dev_count, verifier, train_fp)
    calibration, calibration_fp, calibration_generation = _generate_calibration(
        calibration_seed, calibration_count, verifier, train_fp | dev_fp)
    assert_disjoint_splits(train, dev)
    for row in calibration:
        if _row_fingerprint(row) in train_fp | dev_fp:
            raise ValueError("calibration task overlaps train or dev")

    pilot_path = pilot_path if pilot_path is not None else out / "pilot" / "raw.jsonl"
    pilot, pilot_stats = _load_valid_pilot(pilot_path, verifier, verifier_version)
    pilot, overlap_dropped = exclude_dev_overlaps(pilot, dev)
    pilot_stats["dev_overlap_dropped"] = overlap_dropped
    pilot_stats["kept"] = len(pilot)
    train.extend(pilot)
    all_train_ids = [row["id"] for row in train]
    if len(set(all_train_ids)) != len(all_train_ids):
        raise ValueError("duplicate training record IDs")
    assert_disjoint_splits(train, dev)

    _jsonl(out / "train.jsonl", train)
    _jsonl(out / "dev.jsonl", dev)
    _jsonl(out / "calibration.jsonl", calibration)

    files = {name: hashlib.sha256((out / name).read_bytes()).hexdigest()
             for name in ("train.jsonl", "dev.jsonl", "calibration.jsonl")}
    pilot_file = pilot_path if pilot_path.exists() else None
    input_files = ({pilot_file.name: hashlib.sha256(pilot_file.read_bytes()).hexdigest()}
                   if pilot_file else {})
    manifest = {
        "schema_version": 1,
        "generator_version": GENERATOR_VERSION,
        "source": {"repo": SOURCE_REPO, "commit": SOURCE_COMMIT, "generator": "timetable.tasks.make_task_with_reference"},
        "verifier_version": verifier_version,
        "verifier_source": verifier_source,
        "files_sha256": files,
        "input_files_sha256": input_files,
        "train": [{"id": row["id"], "group": row["group"], "seed": row["seed"],
                   "fingerprint": row["fingerprint"], "source": row["source"]} for row in train],
        "dev": [{"id": row["id"], "group": row["group"], "seed": row["seed"],
                 "fingerprint": row["fingerprint"]} for row in dev],
        "calibration": [{"id": row["id"], "group": row["group"], "seed": row["seed"],
                         "fingerprint": row["fingerprint"]} for row in calibration],
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    stats = {
        "requested": {"train_algorithm_reference": train_count, "dev": dev_count, "calibration": calibration_count},
        "actual": {"train_rows": len(train), "train_algorithm_reference": train_count,
                   "train_pilot": len(pilot), "dev_tasks": len(dev), "calibration_tasks": len(calibration)},
        "generation": {"train": train_generation, "dev": dev_generation, "calibration": calibration_generation},
        "pilot": pilot_stats,
        "deduplication": {"algorithm_duplicate_seeds_replaced": len(train_generation["duplicate_seeds_replaced"]),
                           "dev_duplicate_seeds_replaced": len(dev_generation["duplicate_seeds_replaced"]),
                           "calibration_duplicate_seeds_replaced": len(calibration_generation["duplicate_seeds_replaced"])},
        "split_audit": {"shared_group_count": 0, "shared_fingerprint_count": 0,
                        "train_fingerprints": len(train_fp | {row["fingerprint"] for row in pilot}),
                        "dev_fingerprints": len(dev_fp)},
        "distributions": _distribution(train, dev),
        "output_sha256": files,
        "input_sha256": input_files,
    }
    (out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_readme(out, manifest, stats)
    return {"manifest": manifest, "stats": stats}


def _write_readme(out: Path, manifest: dict[str, Any], stats: dict[str, Any]) -> None:
    pilot = stats["pilot"]
    text = f"""# Timetable dataset provenance

## Source and method

- Generator source: `{SOURCE_REPO}` at commit `{SOURCE_COMMIT}`, copied into this repo as `timetable/contracts.py` and `timetable/tasks.py`.
- Verifier implementation used: `{manifest["verifier_source"]}` (version `{manifest["verifier_version"]}`).
- New SFT answers come from `make_task_with_reference` and are labelled `algorithm_reference`; they are not model outputs.
- Prompt and verifier contract: one JSON schedule per task; every train reference must pass all four scheduling constraints.
- Seed starts: train {stats['generation']['train']['seeds'][0] if stats['generation']['train']['seeds'] else 'none'}, dev {stats['generation']['dev']['seeds'][0] if stats['generation']['dev']['seeds'] else 'none'}, calibration {stats['generation']['calibration']['seeds'][0] if stats['generation']['calibration']['seeds'] else 'none'}. Actual seeds and content hashes are in `manifest.json`.

## Files

- `train.jsonl`: {stats['actual']['train_rows']} rows, including {stats['actual']['train_algorithm_reference']} verified algorithm references and {stats['actual']['train_pilot']} deduplicated pilot answers.
- `dev.jsonl`: {stats['actual']['dev_tasks']} held-out tasks with prompt and task only; no answer is included.
- `calibration.jsonl`: {stats['actual']['calibration_tasks']} separate smoke/prompt-calibration tasks.
- `pilot/raw.jsonl`: original pilot source retained when present. Revalidation found {pilot['passed_verifier']} PASS and {pilot['failed_verifier']} FAIL among {pilot['read']} rows; removed {pilot['duplicates']} duplicate pairs and kept {pilot['kept']} ({pilot['dev_overlap_dropped']} overlapped dev).
- `manifest.json`: selected IDs, seeds, fingerprints, provenance and file hashes.
- `stats.json`: measured row counts and generator distributions.

## Leakage and limitations

Fingerprints use only public task content; classes and rooms are sorted by ID, slots are sorted, and `task_id`/`seed` are excluded. The split audit rejects any shared group or fingerprint between train and dev. Calibration items are separately checked against both splits.

This generator has a narrow distribution: two fixed rooms (capacities 40 and 25), three fixed time slots, four classes by default, the first class needs the larger room, and the first two classes share a teacher. The statistics describe this generated distribution only; they do not establish general timetable-solving ability. Reference answers are constructed algorithmically and are not model outputs.

## Rights and AI use

The Day 19 source snapshot has no `LICENSE` file. Provenance is recorded above; confirm the team's right to reuse and distribute that source before publishing the repository. Synthetic tasks and references are generated locally. AI assistance used for implementation must be recorded in `submission/REPORT.md` per `RULES.md`.
"""
    (out / "README.md").write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "timetable")
    parser.add_argument("--train-count", type=int, default=300)
    parser.add_argument("--dev-count", type=int, default=60)
    parser.add_argument("--calibration-count", type=int, default=10)
    parser.add_argument("--train-seed", type=int, default=1000)
    parser.add_argument("--dev-seed", type=int, default=2000)
    parser.add_argument("--calibration-seed", type=int, default=3000)
    parser.add_argument("--pilot", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    try:
        from timetable.verifier import VERIFIER_VERSION, verify
    except ImportError as exc:
        raise SystemExit("timetable.verifier is not available yet; integrate Person 2's verifier before generating data") from exc
    pilot = args.pilot if args.pilot else None
    result = prepare_dataset(out=args.out, verifier=verify, verifier_version=VERIFIER_VERSION,
                             train_count=args.train_count, dev_count=args.dev_count,
                             calibration_count=args.calibration_count, train_seed=args.train_seed,
                             dev_seed=args.dev_seed, calibration_seed=args.calibration_seed,
                             pilot_path=pilot)
    print(json.dumps(result["stats"]["actual"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
