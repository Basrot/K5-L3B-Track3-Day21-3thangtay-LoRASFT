# Bàn giao dữ liệu timetable · Người 1

## Hai mẫu tích hợp

`handoff_samples.jsonl` gồm hai dòng trích nguyên từ `train.jsonl`, seed 1000 và 1001. Mỗi dòng có `task` và hai lượt `messages`. Người 2 có thể gọi `verify(row["task"], row["messages"][1]["content"])`. Người 3 có thể dùng file này với `--data` khi thử mask audit. Hai mẫu đã nằm trong train, tránh nối thêm lần nữa hoặc đưa vào dev.

## Số liệu cho DATA_CARD và REPORT

- 303 dòng train gồm 300 lịch từ thuật toán và 3 đáp án pilot Gemma 3 4B. Kiểm lại 30 lượt pilot bằng verifier Day 21 v1.1.0, thu được 7 PASS và 23 FAIL, rồi loại 4 cặp đề–lịch trùng. Dev có 60 đề và calibration có 10 đề riêng.
- Audit sơ bộ bằng `labkit.custom.overlap` trên JSONL hiện tại cho exact = 0, near = 60/60 và cùng group = 0. Train/dev không giao fingerprint. Khi chỉ so JSON ở dòng cuối của prompt, còn 1/60 gần trùng. Cặp dev seed 2045 và train seed 1197 chung 21/31 cụm 8 từ của đề dev. Ba lớp đầu giống nhau, còn L04 đổi từ sĩ số 17 và GV03 sang sĩ số 19 và GV02.
- Generator mặc định dùng 4 lớp, 2 phòng và 3 khung giờ cố định. L01 luôn cần phòng lớn và L01/L02 cùng giảng viên. Xem `stats.json` và `manifest.json` để truy vết phân bố, nguồn và hash. Cả 303 lịch train PASS với verifier Day 21 v1.1.0. Benchmark tải đủ 60 đề đúng thứ tự manifest. Repo nguồn chưa có file LICENSE tại commit được ghi trong manifest.

## Đối chiếu trước train

Đã so thêm JSON đề sau khi sắp lớp theo ID, phòng theo ID, khung giờ theo thứ tự và khóa JSON theo tên. Kết quả canonical exact = 0, near = 11/60, cùng group = 0. Bảng dưới ghi một đề train có điểm tương đồng cao nhất cho từng đề dev bị gắn cờ. Các cặp này có khác biệt về sĩ số hoặc giảng viên ở các lớp liệt kê.

| Seed dev | Seed train | Cụm 8 từ trùng | Lớp khác |
|---:|---:|---:|---|
| 2007 | 1265 | 20/31 | L01, L02 |
| 2012 | 1159 | 23/31 | L02 |
| 2028 | 1035 | 21/31 | L03 |
| 2037 | 1139 | 20/31 | L01, L02 |
| 2039 | 1017 | 19/31 | L03, L04 |
| 2044 | 1030 | 20/31 | L01, L02 |
| 2045 | 1197 | 21/31 | L04 |
| 2050 | 1254 | 21/31 | L04 |
| 2051 | 1276 | 21/31 | L04 |
| 2055 | 1230 | 23/31 | L02 |
| 2057 | 1041 | 20/31 | L01, L02 |

Bốn ví dụ few-shot mà evaluator chọn từ thứ tự train hiện tại với seed mặc định 0: `algorithm:timetable-v1:1197:4`, `algorithm:timetable-v1:1215:4`, `algorithm:timetable-v1:1020:4`, `algorithm:timetable-v1:1132:4`.

## Việc cần phối hợp

- Người 2 kiểm chéo các cặp gần trùng và đưa số liệu vào DATA_CARD. Người 1 đã chạy lại CLI bằng verifier Day 21, chấm hai mẫu qua scorer và đối chiếu manifest.
- Người 3 chạy mask audit và audit chính thức, lưu `results/free_check.json`, rồi chốt bộ dữ liệu cùng Người 1 và 2. Sau train và đánh giá, Người 1 đối chiếu số dòng và số mẫu bị bỏ, IDs và k giữa các lượt, hash dữ liệu và danh sách dev giữa HF và GGUF. Người 3 tổng hợp REPORT dựa trên kết quả chạy thực tế.
- Mục Người 1 trong TEAM.md đã có mô tả đóng góp; họ tên, MSSV và tỷ lệ đóng góp chờ thành viên và nhóm điền.
