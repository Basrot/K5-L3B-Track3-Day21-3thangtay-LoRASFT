# Bàn giao phần Người 2 của Lab 21

Nhánh triển khai: `feat/timetable-verifier-benchmark`. Phạm vi là verifier, benchmark Python, kiểm thử và phần mô tả dữ liệu/scorer. Dataset mở rộng do Người 1 tạo; train, phép đo model, regression và export do Người 3 chạy theo [kế hoạch nhóm](superpowers/plans/2026-12-07-lab21-timetable.md).

## Thành phần đã triển khai

| File | Trách nhiệm |
|---|---|
| `timetable/verifier.py` | `verify(task, raw_output) -> Verdict`, `validate_task(task) -> None`, phiên bản 1.1.0 |
| `benchmarks/timetable.py` | `load(path=None) -> list[dict]`, `score(item, reply) -> bool`, CLI kiểm dev |
| `tests/test_timetable_bench.py` | Kiểm luật, JSON, dữ liệu lỗi, loader, CLI và nối evaluator Lab 21 |
| `tests/fixtures/timetable_verifier_cases.jsonl` | 9 ca kiểm thử Day 19 giữ nguyên, không dùng làm dev model |
| `submission/DATA_CARD.md` | Nguồn, phạm vi, cách chấm, giới hạn và các thống kê còn chờ |

Hai file `__init__.py` tối thiểu được thêm để import package ổn định, kể cả khi máy có package khác tên `benchmarks`. Chưa thêm generator/contracts của Người 1 và không sửa logic train/evaluate/export của Người 3.

## Giao diện cho Người 1

Mỗi dòng `data/timetable/dev.jsonl` là một object:

```json
{"id":"timetable-v1:2000:1","group":"timetable-v1:2000:1","task":{"task_id":"timetable-v1:2000:1","seed":2000,"classes":[{"id":"L01","teacher_id":"GV01","size":35}],"rooms":[{"id":"P101","capacity":40}],"slots":["08:00"]},"prompt":"Nội dung render_prompt(task), gồm luật và dữ liệu đề đầy đủ"}
```

Đây chỉ là minh họa cấu trúc với một lớp; không phải đề dev đã sinh hoặc prompt thật để đánh giá. Trong dữ liệu chính, giữ cấu hình 4 lớp của kế hoạch và dùng `render_prompt(task)` từ module Người 1.

- `id` và `group` phải là chuỗi không rỗng và bằng `task.task_id`; mỗi ID xuất hiện một lần. Thứ tự file được giữ nguyên để chốt dev slice.
- `task.seed` bắt buộc là số nguyên, không phải bool hoặc chuỗi, để giữ hợp đồng tái lập đề của Day 19.
- `task.classes`, `task.rooms`, `task.slots` là list không rỗng; ID lớp/phòng/slot không trùng; teacher_id không rỗng; size/capacity là số nguyên dương, không phải bool.
- `prompt` là chuỗi không rỗng mô tả đúng task; không có các field `messages`, `reference`, `completion`, `output`, `tools`, `system` ở item dev. `system` có thể bị Lab 21 đưa vào prompt nên cũng bị chặn. Metadata như source/seed vẫn được giữ.
- Loader báo lỗi kèm đường dẫn và số dòng cho bản ghi hỏng. File thiếu hoặc rỗng không có fallback sang fixture. Loader không sinh dữ liệu, không chứng minh solvability hoặc held-out.
- Mọi lịch tham chiếu train cần kiểm bằng `from timetable.verifier import verify`, đọc `.passed`, `.reason_code`, `.verifier_version`. Mẫu cũ cần chấm lại với phiên bản 1.1.0 và lưu đúng phiên bản; không sửa verdict lịch sử trong pilot gốc.
- Tách train/dev và kiểm trùng nội dung thuộc Người 1; dùng seed khác nhau chưa đủ. Cả nhóm rà soát 10 mẫu PASS khi dataset thật được bàn giao.

## Giao diện cho Người 3

Lệnh từ thư mục gốc repo, sau khi Người 1 bàn giao file thật:

```bash
python -m benchmarks.timetable
python -m pytest -q tests/test_timetable_bench.py
python steps/1_mask_audit.py --data data/timetable/train.jsonl --bench benchmarks/timetable.py --max-length 2048
python steps/3_compare.py --data data/timetable/train.jsonl --adapter adapters/timetable-lora --bench benchmarks/timetable.py --k 3 --shots 4 --temperature 0.7 --max-new 512 --regress logix-sql
python steps/4_export.py --adapter adapters/timetable-lora --bench benchmarks/timetable.py --limit 20 --k 3 --max-new 512 --quants Q4_K_M
```

`python -m benchmarks.timetable --data path/to/dev.jsonl` kiểm cấu trúc file khác; đường dẫn mặc định của `load()` được neo vào repo, không phụ thuộc current working directory. CLI và verifier chỉ dùng thư viện chuẩn. Phép đo Lab 21 vẫn cần requirements của lab và model/GPU theo tác vụ.

`--bench` trỏ tới file Python để Lab 21 gọi scorer của nhóm. Không dùng trực tiếp `--bench data/timetable/dev.jsonl --scorer json`: cách đó so đáp án cố định, không gọi verifier. Không cần `episode()` vì nhiệm vụ chỉ có một lượt trả lời.

Scorer nhận `Reply.text` và không sửa output. Lỗi trả lời nhận FAIL; lỗi file/task/import phải được xử lý trước khi chạy, không gộp vào pass rate model. Nếu muốn thống kê loại lỗi, lưu đầy đủ `Reply.text` trong lúc đánh giá rồi chấm lại bằng verifier, hoặc ghi reason_code ngay khi chấm. Trials chuẩn chỉ giữ tối đa 400 ký tự trong `answer`, không đủ để chấm lại chính xác output dài; dùng preview bị cắt có thể biến lỗi xung đột thành lỗi JSON giả.

## Các ca red-team và điều kiện nghiệm thu

| Ca kiểm | Kết quả mong đợi |
|---|---|
| Hai lịch khác nhau đều hợp lệ; đảo thứ tự lớp | PASS |
| Phòng vừa đủ sức chứa | PASS |
| Thiếu/lặp lớp hoặc ID không có trong đề | FAIL với mã lỗi tương ứng |
| Trùng giảng viên khác phòng; trùng phòng cùng giờ; phòng thiếu chỗ | FAIL với mã lỗi tương ứng |
| JSON lỗi/key trùng/field sai kiểu, fence, lời dẫn, nối hai mảng, output cắt cụt | INVALID_OUTPUT |
| Đề hỏng, ID lớp/phòng/slot trùng, kích thước âm/bool | ValueError của dữ liệu, không phải model FAIL |
| Thiếu dev.jsonl, file rỗng/lỗi, ID benchmark trùng hoặc assistant target lọt vào input | Dừng tải benchmark |
| Hai lượt PASS, một lượt FAIL trên cùng đề, k=3 | pass^3 = 0; mọi token kể cả lượt FAIL được tính |

Kiểm thử dùng lịch và backend scripted, không gọi model thật, không tạo số liệu trong `results/`. Bộ test CLI chạy Python với `-S` để kiểm module không phụ thuộc thư viện bên thứ ba. Bộ fixture nguồn có attribution tại DATA_CARD và đầu module verifier.

## Kết quả kiểm tra trước bàn giao

- `python -m pytest -q tests`: **102 passed, 2 skipped** trên Python 3.11. Hai ca skip là các kiểm tra tokenizer thật cần transformers; đã có cùng tình trạng ở mốc trước thay đổi.
- Đối chiếu cả 30 output pilot Day 19: verifier 1.1.0 và 1.0.0 cho cùng PASS/FAIL và reason_code, trong đó 7 output PASS. Đây là kiểm tra tương thích trên dữ liệu cũ, không phải lần chạy model mới.
- Kiểm thêm 600 lịch tham chiếu từ generator Day 19, seed 0–99 và số lớp 1–6: tất cả PASS qua verifier mới. Đây là kiểm tra thuật toán, không phải pass rate model.
- Hash SHA-256 của file 9 fixture đã sao chép khớp file nguồn Day 19.

## Trạng thái bàn giao và phần còn chờ

- Verifier/scorer có thể dùng ngay khi có dữ liệu đúng contract. Cần Người 1 bàn giao dataset và manifest; chưa có số overlap/fingerprint hay số row train đã đo.
- Cần Người 3 chạy tokenizer audit, train, base/adapted, regression, export và `verify.py` sau khi hoàn thiện deliverables. Chưa có kết quả model hoặc adapter trong phần này.
- Môi trường kiểm thử cục bộ dùng Python 3.11. Hai test gốc yêu cầu transformers/tokenizer bị skip vì chưa cài transformers; không coi chúng là test đã pass. Cần chạy lại trên môi trường Colab đầy đủ.
- Các thành viên điền tên/MSSV và đóng góp thật vào TEAM.md; không tạo danh tính hoặc tự gán phần trăm đóng góp. Có thể dùng mô tả: triển khai verifier 1.1.0, benchmark Python, ca red-team, test tích hợp và DATA_CARD.
- Công cụ AI hỗ trợ triển khai cần được khai trong REPORT theo RULES.md; thành viên phải tự hiểu và giải thích cách chấm.
