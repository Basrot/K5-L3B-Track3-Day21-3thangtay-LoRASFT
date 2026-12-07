# Timetable dataset provenance

## Source and method

- Generator source: `K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab` at commit `0c58075535902e9e0394c823f26c6d74db6ab604`, copied into this repo as `timetable/contracts.py` and `timetable/tasks.py`.
- Verifier implementation used: `src.verifier.verify from Day 19 commit 0c58075535902e9e0394c823f26c6d74db6ab604; rerun through timetable.verifier.verify before freeze` (version `1.0.0`).
- New SFT answers come from `make_task_with_reference` and are labelled `algorithm_reference`; they are not model outputs.
- Prompt and verifier contract: one JSON schedule per task; every train reference must pass all four scheduling constraints.
- Seed starts: train 1000, dev 2000, calibration 3000. Actual seeds and content hashes are in `manifest.json`.

## Files

- `train.jsonl`: 303 rows, including 300 verified algorithm references and 3 deduplicated pilot answers.
- `dev.jsonl`: 60 held-out tasks with prompt and task only; no answer is included.
- `calibration.jsonl`: 10 separate smoke/prompt-calibration tasks.
- `pilot/raw.jsonl`: original pilot source retained when present. Revalidation found 7 PASS and 23 FAIL among 30 rows; removed 4 duplicate pairs and kept 3 (0 overlapped dev).
- `manifest.json`: selected IDs, seeds, fingerprints, provenance and file hashes.
- `stats.json`: measured row counts and generator distributions.

## Leakage and limitations

Fingerprints use only public task content; classes and rooms are sorted by ID, slots are sorted, and `task_id`/`seed` are excluded. The split audit rejects any shared group or fingerprint between train and dev. Calibration items are separately checked against both splits.

This generator has a narrow distribution: two fixed rooms (capacities 40 and 25), three fixed time slots, four classes by default, the first class needs the larger room, and the first two classes share a teacher. The statistics describe this generated distribution only; they do not establish general timetable-solving ability. Reference answers are constructed algorithmically and are not model outputs.

## Rights and AI use

The Day 19 source snapshot has no `LICENSE` file. Provenance is recorded above; confirm the team's right to reuse and distribute that source before publishing the repository. Synthetic tasks and references are generated locally. AI assistance used for implementation must be recorded in `submission/REPORT.md` per `RULES.md`.
