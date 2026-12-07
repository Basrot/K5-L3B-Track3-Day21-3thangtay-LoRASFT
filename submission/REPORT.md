# LAB 21 · Báo cáo (1 trang)

Nhóm: 3thangtay (Thiều Thế Ngọc, Nguyễn Gia Nam, Trần Trọng Đức Tài) · Máy: Colab T4 · Adapter: live do nhóm train
Đường: tự do (dữ liệu và benchmark xếp lịch Day 19 của nhóm) · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-3thangtay-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1Uke4jK767TMdsW7baJnwRLs7ZoAq5qLe?usp=drive_link · Công cụ AI đã dùng: Gemini (Antigravity), Codex

## 1 · Mask audit
Audit xếp lịch ở `results/free_check.json` và `submission/mask_audit.md`: với `--mask last`, chỉ JSON lịch của assistant và `<|im_end|>` mang loss (`100/398` token ở dòng mẫu, `25.22%` toàn tập 303 dòng); prompt và tiền tố thinking bị loại, không có lượt tool. Riêng `results/mask_audit.json` là ví dụ đối chiếu **LogiX, mode=everything**, không phải audit hoặc cấu hình train xếp lịch.

## 2 · Train
Config: r=16, α=32, target=all-linear, lr=2e-4, epochs=1, max_length=2048 · rows: 303 (10,092,544 trainable params) · thời gian: 1.4 phút.
Training loss chỉ phản ánh mức độ khớp token JSON trên tập train, không đảm bảo đáp án thỏa mãn đồng thời 4 luật xếp lịch trên đề mới; vì vậy nhóm không chọn hoặc đánh giá adapter theo loss mà đo trực tiếp qua `pass^k` ở bước 3.

Nguồn: 300 lịch thuật toán + 3 output pilot đã chấm lại/khử trùng. Audit p50/p95/max = 398/398/449 token, skipped=0. Người 2 đã rà soát 10 mẫu PASS và kiểm lại cả 303 lịch, prompt–task, manifest/hash. Các thông số thời gian/số tham số train ở trên do Người 3 bàn giao; repo chưa kèm `train_meta.json` để kiểm độc lập.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3, 60 đề)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.12 | 5637 |
| adapted | zero | 0.22 | 905 |
| regression: contract còn lại | base → adapted | 0.13 → 0.00 | |

Trong lần đo này, adapter đạt pass^3 cao hơn base tốt nhất (`few` 4 ví dụ: `0.1167 → 0.2167`; pass^1 `0.3500 → 0.4389`), đồng thời dùng ít hơn khoảng 6,2 lần token cho mỗi lượt giải đúng (`5637 → 905`). Đổi lại, regression LogiX SQL giảm từ `0.1333` xuống `0.0000`; tỷ lệ đúng format SQL giảm từ `0.69` về `0.00`. Các chỉ số pass và token đã tính lại từ trials, chấm lại toàn bộ câu trả lời xếp lịch đã lưu không thấy lệch scorer. Không suy từ một lần đo rằng adapter luôn tốt hơn trên phân bố khác.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF, 20 đề) | — | 0.20 |
| custom-f16.gguf | 1198.2 | 0.30 |
| custom-Q4_K_M.gguf | 396.7 | 0.25 |

Trên cùng 20 đề và k=3, pass^1 đều là `0.4667`; pass^3 HF/f16/Q4_K_M = `0.20/0.30/0.25`. Chưa thấy giảm điểm tổng hợp trên slice này, nhưng chưa lặp seed hoặc kiểm định để quy chênh lệch cho ngẫu nhiên hay cho export. Task IDs đã đối chiếu đúng slice; GGUF có chat template theo `results/export.json`.

## 5 · Điều chúng tôi chưa chắc
Dữ liệu có phân bố hẹp: 4 lớp, 2 phòng 40/25 chỗ, 3 giờ cố định; L01 cần phòng lớn, L01/L02 chung giảng viên. Audit prompt đầy đủ exact/near/group = **0/60/0**, không có fingerprint chung; sau bỏ luật và chuẩn hóa nội dung đề vẫn còn **11/60 đề gần trùng** với train. Các cặp khác sĩ số/giảng viên nhưng rất gần nhau, có thể làm đánh giá lạc quan; xem DATA_CARD và `data/timetable/HANDOFF.md`. Không thay dataset hoặc kết quả sau đánh giá. Một seed train, k=3, temperature=0.7, max_new=512; export chỉ 20 đề và regression SQL suy giảm mạnh, nên chưa kết luận khả năng tổng quát rộng hơn.
