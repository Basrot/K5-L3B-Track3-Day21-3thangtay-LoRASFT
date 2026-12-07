# Kết quả bước 3 · đường tự do

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-custom-zero | custom | zero | 0.00 | 0.00 | — | 297 | — | live |
| base-custom-few | custom | few | 0.35 | 0.12 | — | 1873 | 5637 | live |
| base-sql-few | sql | few | 0.23 | 0.13 | 0.69 | 471 | 2216 | live |
| adapted-custom-zero | custom | zero | 0.44 | 0.22 | — | 297 | 905 | live |
| adapted-sql-few | sql | few | 0.00 | 0.00 | 0.00 | 471 | — | live |

```json
{
 "track": "free",
 "trained_contract": "custom",
 "bench": "benchmarks/timetable.py",
 "data": "data/timetable/train.jsonl",
 "model": "Qwen/Qwen3-0.6B",
 "best_base_prompt": "few",
 "k": 3,
 "n_items": 60,
 "shots": 4,
 "pass_k": {
  "base_best": 0.1167,
  "adapted": 0.2167
 },
 "mean_score": {
  "base_best": 0.35,
  "adapted": 0.4389
 },
 "tokens_per_solved": {
  "base_best": 5637,
  "adapted": 905
 },
 "regression": {
  "contract": "sql",
  "base": 0.1333,
  "adapted": 0.0,
  "delta": -0.1333
 },
 "overlap": {
  "items": 60,
  "exact": 0,
  "near": 60,
  "same_group": 0,
  "examples": [
   "timetable-v1:2000:4",
   "timetable-v1:2001:4",
   "timetable-v1:2002:4",
   "timetable-v1:2003:4",
   "timetable-v1:2004:4"
  ]
 }
}
```
