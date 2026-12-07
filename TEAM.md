# LAB 21 · Nhóm

Tên nhóm: 3thangtay · Lớp: L3B · Repo: K5-L3B-Track3-Day21-3thangtay-LoRASFT

| STT | Họ và tên | MSSV | Vai trò | Đã nộp link LMS |
|---|---|---|---|---|
| 1 | [điền]  | [điền] | dữ liệu timetable và kiểm tra rò rỉ | [có / chưa] |
| 2 | Nguyễn Gia Nam (trưởng nhóm) | 2A202603761 | verifier, benchmark và kiểm thử | [có / chưa] |
| 3 | Trần Trọng Đức Tài | 2A202603732 | tích hợp, train, đánh giá và export | chưa |

Nhóm 1 người chỉ cần điền dòng 1. Xoá các dòng không dùng.

# Cá nhân

Mỗi thành viên có một mục, đặt tên theo mẫu `## HoVaTen-MSSV` (không dấu).

## NguyenGiaNam-2A202603761

- Phần việc phụ trách: Người 2 — verifier và benchmark cho bài toán xếp lịch Day 19 trong đường tự do Lab 21; hỗ trợ chuẩn bị dữ liệu và đánh giá ở CP2–CP3.
- Đã thực hiện: đưa verifier sang package độc lập phiên bản `1.1.0`, kiểm bốn luật xếp lịch và phân biệt dữ liệu đề hỏng với câu trả lời sai của model. Xây benchmark `load()/score()` dùng chung cho evaluator HF và GGUF, kiểm hợp đồng dữ liệu, chặn field `system` có thể làm lộ đáp án và kiểm `seed` phục vụ tái lập.
- Kiểm thử: bổ sung các ca thử lừa verifier, lịch hợp lệ thay thế, dữ liệu lỗi và tích hợp evaluator Lab 21. Bộ test toàn repo tại thời điểm bàn giao đạt **102 passed, 2 skipped**; hai test tokenizer thật bị bỏ qua do thiếu `transformers`. Đối chiếu 30 output pilot Day 19 giữ nguyên PASS/FAIL và mã lỗi; 600 lịch tham chiếu sinh bằng thuật toán đều PASS, không phải kết quả chạy model mới.
- Tài liệu: cập nhật `submission/DATA_CARD.md`, mô tả nguồn, cách chấm, giới hạn và thống kê còn chờ; viết hướng dẫn bàn giao cho Người 1 và Người 3, cập nhật trạng thái trong kế hoạch nhóm.
- Bằng chứng: commit `4270adf`, `cef695f`, merge `368b5e8`; [verifier](timetable/verifier.py), [benchmark](benchmarks/timetable.py), [kiểm thử](tests/test_timetable_bench.py) và [tài liệu bàn giao](docs/person2-timetable-handoff.md). Nhánh triển khai: `feat/timetable-verifier-benchmark`.
- Phần còn phối hợp: đọc 10 mẫu PASS cùng Người 1 sau khi có dataset mở rộng, rà soát held-out và bổ sung số liệu thực vào DATA_CARD/REPORT khi Người 3 chạy thí nghiệm. Chưa thực hiện train, đánh giá model hay export trong phạm vi phần Người 2.
- Tỷ lệ đóng góp: chờ nhóm thống nhất sau khi tích hợp đầy đủ.
- Công cụ AI đã dùng: Codex hỗ trợ triển khai code, kiểm thử, review và soạn tài liệu.

## Người 1 (chờ họ tên và MSSV)

- Đã làm: đưa generator Day 19 vào Day 21, xây pipeline tạo và lọc dữ liệu, kiểm tra rò rỉ train/dev và chuẩn bị hai mẫu bàn giao. Đã sinh lại bộ dữ liệu bằng verifier Day 21 v1.1.0 và kiểm benchmark trên `main`.
- Bằng chứng: [bàn giao dữ liệu](data/timetable/HANDOFF.md), [manifest](data/timetable/manifest.json) và [thống kê](data/timetable/stats.json).
- Đóng góp: chờ nhóm thống nhất.

## TranTrongDucTai-2A202603732

- Checkpoint đã làm: [CP1 / CP2 / CP3 / CP4] (đang chuẩn bị môi trường Colab T4 và notebook)
- Đã làm gì: Cập nhật `notebooks/Lab21_colab.ipynb` cho đường tự do bài toán xếp lịch Day 19 (CP1–CP4 và backup Drive); chuẩn bị chạy kiểm thử, audit, train LoRA, đánh giá và export GGUF.
- Đóng góp: chờ nhóm thống nhất sau khi tích hợp đầy đủ.
