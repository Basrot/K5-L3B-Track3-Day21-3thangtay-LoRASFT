# LAB 21 · Nhóm

Tên nhóm: 3thangtay · Lớp: L3B · Repo: K5-L3B-Track3-Day21-3thangtay-LoRASFT

| STT | Họ và tên | MSSV | Vai trò | Đã nộp link LMS |
|---|---|---|---|---|
| 1 | Thiều Thế Ngọc | 2A202603788 | chuẩn bị dữ liệu xếp lịch và kiểm tra rò rỉ | [có / chưa] |
| 2 | Nguyễn Gia Nam (trưởng nhóm) | 2A202603761 | verifier, benchmark và kiểm thử | [có / chưa] |
| 3 | Trần Trọng Đức Tài | 2A202603732 | tích hợp, train, đánh giá và export | chưa |

# Cá nhân

## NguyenGiaNam-2A202603761

- Phần việc phụ trách: Người 2 — verifier và benchmark cho bài toán xếp lịch Day 19 trong đường tự do Lab 21; hỗ trợ chuẩn bị dữ liệu và đánh giá ở CP2–CP3.
- Đã thực hiện: đưa verifier sang package độc lập phiên bản `1.1.0`, kiểm bốn luật xếp lịch và phân biệt dữ liệu đề hỏng với câu trả lời sai của model. Xây benchmark `load()/score()` dùng chung cho evaluator HF và GGUF, kiểm hợp đồng dữ liệu, chặn field `system` có thể làm lộ đáp án và kiểm `seed` phục vụ tái lập.
- Kiểm thử: bổ sung các ca thử lừa verifier, lịch hợp lệ thay thế, dữ liệu lỗi và tích hợp evaluator Lab 21. Bộ test toàn repo tại thời điểm bàn giao đạt **102 passed, 2 skipped**; hai test tokenizer thật bị bỏ qua do thiếu `transformers`. Đối chiếu 30 output pilot Day 19 giữ nguyên PASS/FAIL và mã lỗi; 600 lịch tham chiếu sinh bằng thuật toán đều PASS, không phải kết quả chạy model mới.
- Tài liệu: hoàn thiện `submission/DATA_CARD.md` với nguồn, cách chấm, giới hạn và thống kê thực đo; viết hướng dẫn bàn giao cho Người 1 và Người 3, cập nhật REPORT và trạng thái trong kế hoạch nhóm.
- Bằng chứng: commit `4270adf`, `cef695f`, merge `368b5e8`; [verifier](timetable/verifier.py), [benchmark](benchmarks/timetable.py), [kiểm thử](tests/test_timetable_bench.py) và [tài liệu bàn giao](docs/person2-timetable-handoff.md). Nhánh triển khai: `feat/timetable-verifier-benchmark`.
- Nghiệm thu tích hợp: đã rà soát 10 mẫu PASS (7 thuật toán, 3 pilot), kiểm lại 303 lịch train, prompt–task, manifest/hash và split; tái hiện 11/60 đề gần trùng sau chuẩn hóa và ghi giới hạn. Đối chiếu trials, scorer và đúng dev slice HF/GGUF; cập nhật DATA_CARD, REPORT, checklist và phân biệt audit xếp lịch với ví dụ LogiX mode=everything. Bằng chứng chi tiết trong tài liệu bàn giao; không sinh lại dữ liệu hoặc chạy lại model. Bộ test sau tích hợp đạt 112 passed, 2 skipped do thiếu transformers cho tokenizer thật.
- Tỷ lệ đóng góp: chờ nhóm thống nhất sau khi tích hợp đầy đủ.
- Công cụ AI đã dùng: Codex hỗ trợ triển khai code, kiểm thử, review và soạn tài liệu.

## ThieuTheNgoc-2A202603788

- Phụ trách chuẩn bị dữ liệu xếp lịch cho Lab 21. Em đưa bộ sinh đề Day 19 vào Day 21, xây pipeline sinh và lọc dữ liệu có thể tái lập, ghi seed, nguồn và hash vào manifest, rồi chuẩn bị hai mẫu để nhóm thử tích hợp.
- Em bàn giao 303 mẫu train gồm 300 lịch tham chiếu do thuật toán sinh và 3 đáp án từ pilot Gemma 3 4B sau khi chấm lại và loại trùng. Bộ dev có 60 đề, tập hiệu chỉnh có 10 đề riêng. Cả 303 lịch train và hai mẫu bàn giao đều đạt với verifier Day 21 v1.1.0. Benchmark tải đủ 60 đề dev và 74 bài kiểm thử dữ liệu và benchmark đều qua.
- Kiểm tra rò rỉ cho thấy train và dev có 0 prompt trùng chính xác, 0 group chung và 0 fingerprint chung. Trên prompt đầy đủ, 60/60 đề dev bị gắn cờ gần trùng. Sau khi bỏ phần luật chung và chuẩn hóa JSON đề, còn 11/60 đề dev bị gắn cờ. Các cặp tương ứng và những lớp khác nhau đã được ghi trong tài liệu bàn giao và được Người 2 đối chiếu trong đợt nghiệm thu tích hợp.
- Bằng chứng bàn giao trên `main` ở các commit `f5cca11` và `6f62d8f`. [Tài liệu bàn giao](data/timetable/HANDOFF.md) · [Manifest](data/timetable/manifest.json) · [Thống kê](data/timetable/stats.json)
- Nghiệm thu tích hợp: Người 2 đã kiểm chéo các cặp gần trùng, thống kê audit Người 3 bàn giao, hash/manifest dữ liệu, số row trong log train và danh sách đề/k giữa các run HF/GGUF. Kết quả và giới hạn được đồng bộ trong DATA_CARD, REPORT và [biên bản nghiệm thu](docs/person2-timetable-handoff.md#nghiệm-thu-dữ-liệu-và-kết-quả-tích-hợp).
- Tỷ lệ đóng góp chờ nhóm thống nhất. Codex hỗ trợ triển khai, kiểm thử và soạn báo cáo cá nhân.

## TranTrongDucTai-2A202603732

- Checkpoint đã làm: CP1, CP2, CP3, CP4
- Đã làm gì: Cập nhật `notebooks/Lab21_colab.ipynb` cho đường tự do bài toán xếp lịch Day 19; chạy mask audit (`303` dòng, `25.2%` supervised), train LoRA trên Colab T4 (`1.4` phút, `10,092,544` tham số), chạy đánh giá so sánh `base` (`few`: `pass^3 = 0.12`) vs `adapted` (`zero`: `pass^3 = 0.22`) cùng regression `logix-sql` (`0.13 → 0.00`), export GGUF (`f16`, `Q4_K_M`) chạy lại slice 20 đề, upload weights lên Drive và hoàn thiện `submission/mask_audit.md`, `submission/REPORT.md`.
- Đóng góp: chờ nhóm thống nhất sau khi tích hợp đầy đủ.
