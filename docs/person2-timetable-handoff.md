# Bàn giao phần Người 2 của Lab 21

Nhánh triển khai: `feat/timetable-verifier-benchmark`. Phạm vi là verifier, benchmark Python, kiểm thử và phần mô tả dữ liệu/scorer. Dataset mở rộng do Người 1 tạo; train, phép đo model, regression và export do Người 3 chạy theo [kế hoạch nhóm](superpowers/plans/2026-12-07-lab21-timetable.md).

## Thành phần đã triển khai

| File | Trách nhiệm |
|---|---|
| `timetable/verifier.py` | `verify(task, raw_output) -> Verdict`, `validate_task(task) -> None`, phiên bản 1.1.0 |
| `benchmarks/timetable.py` | `load(path=None) -> list[dict]`, `score(item, reply) -> bool`, CLI kiểm dev |
| `tests/test_timetable_bench.py` | Kiểm luật, JSON, dữ liệu lỗi, loader, CLI và nối evaluator Lab 21 |
| `tests/fixtures/timetable_verifier_cases.jsonl` | 9 ca kiểm thử Day 19 giữ nguyên, không dùng làm dev model |
| `submission/DATA_CARD.md` | Nguồn, phạm vi, cách chấm, thống kê audit và giới hạn gần trùng đã nghiệm thu |

Hai file `__init__.py` tối thiểu được thêm để import package ổn định, kể cả khi máy có package khác tên `benchmarks`. Generator/contracts của Người 1 và kết quả CP1–CP4 của Người 3 hiện đã tích hợp; đợt nghiệm thu Người 2 không sửa code, dataset hoặc các JSON kết quả chạy.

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
- Tách train/dev và kiểm trùng nội dung thuộc Người 1; dùng seed khác nhau chưa đủ. Người 2 đã đối chiếu dữ liệu/tài liệu bàn giao và rà soát 10 mẫu PASS như biên bản bên dưới.

## Giao diện cho Người 3

Lệnh từ thư mục gốc repo với dữ liệu đã bàn giao; chỉ dùng khi chủ động tái lập thí nghiệm, không cần chạy lại để cập nhật báo cáo:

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

## Nghiệm thu dữ liệu và kết quả tích hợp

Đối chiếu dữ liệu/kết quả nhóm bàn giao tại commit `e78441a` và output notebook bổ sung ở `077ba34`. Chọn 7 mẫu thuật toán ở các vị trí 1, 50, 100, 150, 200, 250, 300 của train và cả 3 mẫu pilot, không chọn theo kết quả model dev. Đã đọc các trường lớp, giảng viên, sĩ số, phòng và giờ; kiểm lại độc lập đủ lớp/ID, sức chứa, cặp phòng–giờ và giảng viên–giờ, đồng thời chạy verifier 1.1.0.

| Task ID | Nguồn | Số chỗ dư ít nhất trong một phòng được gán | Kết quả bốn luật |
|---|---|---:|---|
| timetable-v1:1000:4 | algorithm_reference | 7 | PASS |
| timetable-v1:1049:4 | algorithm_reference | 4 | PASS |
| timetable-v1:1099:4 | algorithm_reference | 3 | PASS |
| timetable-v1:1149:4 | algorithm_reference | 3 | PASS |
| timetable-v1:1199:4 | algorithm_reference | 4 | PASS |
| timetable-v1:1249:4 | algorithm_reference | 3 | PASS |
| timetable-v1:1299:4 | algorithm_reference | 0 | PASS |
| timetable-v1:2:4 | pilot_model | 0 | PASS |
| timetable-v1:4:4 | pilot_model | 0 | PASS |
| timetable-v1:5:4 | pilot_model | 1 | PASS |

Mỗi mẫu có đúng 4 lớp; mọi phòng đủ chỗ, không trùng phòng hoặc giảng viên trong một khung giờ. Các mẫu có chỗ dư bằng 0 kiểm cả biên sức chứa vừa đủ. Đây là nghiệm thu trên dữ liệu/tài liệu Người 1 đã push với AI hỗ trợ Nam, không ghi nhận một buổi kiểm tra trực tiếp chung của các thành viên.

Đã kiểm lại toàn bộ 303 target train là PASS, nội dung prompt train/dev khớp luật và task sau khi bỏ khác biệt thứ tự key JSON. Hash train/dev/calibration khớp stats, thứ tự train/dev khớp manifest; các split không giao group hoặc fingerprint. Chuẩn hóa nội dung đề rồi đo lại gần trùng tái hiện 11/60 đề dev; cả 11 cặp trong `data/timetable/HANDOFF.md` khác sĩ số/giảng viên ở 1–2 lớp. Cần khai giới hạn này, không coi zero fingerprint overlap là bằng chứng độc lập hoàn toàn và không thay dataset sau khi có điểm.

Đã tính lại pass^k, pass^1, per_task và token/solved từ toàn bộ trials, kiểm cùng task IDs/k giữa các nhánh và đúng 20 đề đầu cho HF/GGUF. Tất cả câu trả lời xếp lịch trong các run đã lưu đều dưới ngưỡng preview 400 ký tự, chấm lại bằng verifier không lệch nhãn PASS/FAIL. Kết quả chính giữ nguyên: base-few/adapted pass^3 = 0.1167/0.2167, SQL = 0.1333/0.0000; HF/f16/Q4_K_M trên slice = 0.20/0.30/0.25.

Audit xếp lịch chính là `results/free_check.json` và `submission/mask_audit.md`, mask=last, 303 row, supervised share=0.2522. `results/mask_audit.json` là ví dụ LogiX A-0002 mode=everything (1194/1194 token mang loss), không phải cấu hình train xếp lịch. Các file JSON kết quả được giữ nguyên.

## Trạng thái sau nghiệm thu

- Phần kiểm dữ liệu/scorer và đồng bộ DATA_CARD/REPORT của Người 2 đã hoàn thành. Bộ test tích hợp toàn repo đạt 112 passed, 2 skipped trên Python 3.11; hai ca tokenizer thật vẫn skip do thiếu transformers, không coi là đã pass. `verify.py` kiểm hồ sơ nộp riêng với kiểm thử code.
- Số row/token/overlap lấy từ audit/stats và chỉ số đánh giá tính lại từ trials. Output train trong notebook đã lưu xác nhận 303 row, 10.092.544 tham số trainable và 1,4 phút; các số này khớp REPORT, không phải kết quả train mới trong đợt nghiệm thu.
- Tên/MSSV và đóng góp Nam đã có trong TEAM; tỷ lệ đóng góp chờ nhóm thống nhất. Mỗi người tự xác nhận trạng thái nộp LMS; quyền truy cập link weights cho người chấm chưa được xác minh trong đợt nghiệm thu này.
- Công cụ AI đã được khai trong TEAM và REPORT. Các thành viên vẫn cần tự đọc và giải thích phần nhận xét, cách chấm và giới hạn phép đo theo RULES.md.
