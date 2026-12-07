# Mask audit · đường tự do · data/timetable/train.jsonl · row algorithm:timetable-v1:1000:4

## Phần được tính loss (100 / 398 token)

```text
[{"class_id":"L01","room_id":"P101","slot_id":"13:00"},{"class_id":"L02","room_id":"P101","slot_id":"10:00"},{"class_id":"L03","room_id":"P102","slot_id":"08:00"},{"class_id":"L04","room_id":"P102","slot_id":"10:00"}]<|im_end|>
```

## Phần chỉ là context (trích)

```text
 một lớp trong mỗi khung giờ.
4. Mỗi giảng viên chỉ dạy tối đa một lớp trong mỗi khung giờ, kể cả ở hai phòng khác nhau.
Chỉ trả về một mảng JSON. Mỗi phần tử có đúng ba trường chuỗi class_id, room_id và slot_id.
Dữ liệu đề:
{"classes": [{"id": "L02", "teacher_id": "GV01", "size": 27}, {"id": "L04", "teacher_id": "GV02", "size": 18}, {"id": "L03", "teacher_id": "GV03", "size": 16}, {"id": "L01", "teacher_id": "GV01", "size": 26}], "rooms": [{"id": "P101", "capacity": 40}, {"id": "P102", "capacity": 25}], "slots": ["08:00", "10:00", "13:00"]}<|im_end|>
<|im_start|>assistant
<think>

</think>



```

| Kiểm tra | Kết quả |
|---|---|
| examples → rows | 303 → 303 (mask last) |
| tokens per row (p50 / p95 / max) | 398 / 398 / 449 |
| supervised share of all tokens | 25.2% |
| rows skipped | 0 |
| this row: supervised tokens | 100 / 398 |
| tool results supervised? | False |
| benchmark | 60 items · scorer python score() |
| overlap train ↔ bench (exact / near / same group) | 0 / 60 / 0 |

## Nhận xét của bạn

Dữ liệu train gồm 303 dòng (`300` lịch tham chiếu thuật toán đạt kiểm định và `3` mẫu pilot Gemma đã khử trùng, không đưa mẫu FAIL vào train), độ dài p50/p95/max là `398 / 398 / 449` token nên không có dòng nào bị cắt hoặc bỏ qua ở ngưỡng `max_length = 2048`. Với `--mask last` trên bài toán một lượt, chỉ toàn bộ mảng JSON lịch của `assistant` và `<|im_end|>` được tính loss (`100 / 398` token ở dòng mẫu, trung bình `25.2%` toàn tập), còn phần `user` prompt (luật xếp lịch và dữ liệu đề) cùng tiền tố `<think></think>` hoàn toàn bị mask để model chỉ học sinh lời giải thay vì học thuộc lại đề. Nhiệm vụ này không có lượt `tool`, nên không có tool result nào lọt vào phần tính loss (`tool results supervised? = False`). Kiểm tra held-out trên 60 đề dev cho `exact = 0` và `same_group = 0`; chỉ số `near = 60` xuất hiện do mọi đề dùng chung đoạn mô tả 4 luật ở đầu prompt, còn kiểm tra fingerprint riêng của đề cho thấy tập train và dev không giao nhau.
