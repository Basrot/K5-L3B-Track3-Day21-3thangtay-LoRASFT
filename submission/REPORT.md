# LAB 21 · Báo cáo (1 trang)

Nhóm: 3thangtay (Thiều Thế Ngọc, Nguyễn Gia Nam, Trần Trọng Đức Tài) · Máy: Colab T4 · Adapter: live do nhóm train
Đường: tự do (dữ liệu và benchmark xếp lịch Day 19 của nhóm) · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-3thangtay-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://drive.google.com/drive/folders/1Uke4jK767TMdsW7baJnwRLs7ZoAq5qLe?usp=drive_link · Công cụ AI đã dùng: Gemini (Antigravity), Codex

## 1 · Mask audit
Với `--mask last` trên bài toán xếp lịch một lượt, chỉ toàn bộ mảng JSON lịch của `assistant` và `<|im_end|>` được tính loss (`100 / 398` token ở dòng mẫu, `25.2%` toàn tập 303 dòng). Phần `user` prompt (4 luật và dữ liệu đề) cùng tiền tố `<think></think>` bị loại khỏi loss để model không học thuộc đề bài, và không có tool result nào mang loss (`False`). Kiểm tra held-out cho `exact = 0`, `same_group = 0` (`near = 60` do dùng chung đoạn mô tả luật ở đầu prompt; fingerprint đề tách biệt).

## 2 · Train
Config: r=16, α=32, target=all-linear, lr=2e-4, epochs=1, max_length=2048 · rows: 303 (10,092,544 trainable params) · thời gian: 1.4 phút.
Training loss chỉ phản ánh mức độ khớp token JSON trên tập train, không đảm bảo đáp án thỏa mãn đồng thời 4 luật xếp lịch trên đề mới; vì vậy nhóm không chọn hoặc đánh giá adapter theo loss mà đo trực tiếp qua `pass^k` ở bước 3.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3, 60 đề)

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.12 | 5637 |
| adapted | zero | 0.22 | 905 |
| regression: contract còn lại | base → adapted | 0.13 → 0.00 | |

Kết luận: LoRA SFT thắng prompt mạnh nhất của base (`few` 4 ví dụ: `pass^3` tăng từ `0.12` lên `0.22`, tức `0.1167 → 0.2167`; `pass^1` tăng từ `0.35` lên `0.44`), đồng thời giảm ~6.2× lượng token tiêu tốn mỗi lượt giải đúng (`5637 → 905` tokens/solved) do prompt `zero` chỉ tốn `297` token/call so với `1873`. Đổi lại, adapter bị tụt mạnh trên contract không train (`logix-sql` few-shot giảm từ `0.13` xuống `0.00`, tỷ lệ đúng format ```` ```sql ```` giảm từ `0.69` về `0.00`) do quen xuất thẳng mảng JSON thuần.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF, 20 đề) | — | 0.20 |
| custom-f16.gguf | 1198.2 | 0.30 |
| custom-Q4_K_M.gguf | 396.7 | 0.25 |

Export và lượng tử hóa không làm suy giảm chất lượng trên 20 đề dev slice (`pass^1` giữ nguyên `0.4667` ở cả HF, `f16` và `Q4_K_M`; chênh lệch `pass^3` `0.20 → 0.30 / 0.25` nằm trong dao động ngẫu nhiên với `k = 3`, `temperature = 0.7`). Chat template đã được nhúng đầy đủ trong GGUF (`template_in_gguf = true`).

## 5 · Điều chúng tôi chưa chắc
Dữ liệu sinh từ generator Day 19 có phân bố hẹp (4 lớp, 2 phòng `40/25`, 3 khung giờ cố định; `L01` luôn cần phòng lớn và `L01/L02` chung giảng viên), nên kết quả chưa đại diện cho bài toán xếp lịch tổng quát hơn. Phép đo dùng một seed train duy nhất với `k = 3`, `temperature = 0.7`, `max_new = 512`; phần export chỉ chạy trên slice 20 đề đầu chứ chưa chạy cả 60 đề, và adapter bị quên hẳn format `sql` ở regression check.
