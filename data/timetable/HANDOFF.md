# Bàn giao dữ liệu timetable · Người 1

## Hai mẫu tích hợp

`handoff_samples.jsonl` gồm hai dòng trích nguyên từ `train.jsonl`, seed 1000 và 1001. Mỗi dòng có `task` và hai lượt `messages`. Người 2 có thể gọi `verify(row["task"], row["messages"][1]["content"])`. Người 3 có thể dùng file này với `--data` khi thử mask audit. Hai mẫu đã nằm trong train, tránh nối thêm lần nữa hoặc đưa vào dev.

## Số liệu cho DATA_CARD và REPORT

- 303 dòng train gồm 300 lịch từ thuật toán và 3 đáp án pilot Gemma 3 4B. Kiểm lại 30 lượt pilot bằng verifier Day 19 v1.0.0, thu được 7 PASS và 23 FAIL, rồi loại 4 cặp đề–lịch trùng. Dev có 60 đề và calibration có 10 đề riêng.
- Audit sơ bộ bằng `labkit.custom.overlap` trên JSONL hiện tại cho exact = 0, near = 60/60 và cùng group = 0. Train/dev không giao fingerprint. Khi chỉ so JSON ở dòng cuối của prompt, còn 1/60 gần trùng. Cặp dev seed 2045 và train seed 1197 chung 21/31 cụm 8 từ của đề dev. Ba lớp đầu giống nhau, còn L04 đổi từ sĩ số 17 và GV03 sang sĩ số 19 và GV02.
- Generator mặc định dùng 4 lớp, 2 phòng và 3 khung giờ cố định. L01 luôn cần phòng lớn và L01/L02 cùng giảng viên. Xem `stats.json` và `manifest.json` để truy vết phân bố, nguồn và hash. Số liệu hiện tại dùng verifier Day 19. Repo nguồn chưa có file LICENSE tại commit được ghi trong manifest.

## Việc cần phối hợp

- Người 2 tích hợp verifier và benchmark, chạy hai mẫu, kiểm chéo cặp gần trùng và đưa số liệu vào DATA_CARD. Người 1 chạy lại CLI với verifier Day 21 khi đã tích hợp và đối chiếu manifest.
- Người 3 chạy mask audit và audit chính thức, lưu `results/free_check.json`, rồi chốt bộ dữ liệu cùng Người 1 và 2. Sau train và đánh giá, Người 1 đối chiếu số dòng và số mẫu bị bỏ, IDs và k giữa các lượt, hash dữ liệu và danh sách dev giữa HF và GGUF. Người 3 tổng hợp REPORT dựa trên kết quả chạy thực tế.
- Nội dung đóng góp để điền TEAM.md khi có họ tên, MSSV và tỷ lệ đóng góp: đưa generator timetable vào Day 21, xây dựng pipeline lọc và sinh bộ dữ liệu có thể tái lập, kiểm rò rỉ train/dev và chuẩn bị mẫu bàn giao.
