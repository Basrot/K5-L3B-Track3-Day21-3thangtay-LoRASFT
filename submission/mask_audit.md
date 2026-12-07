# Mask audit · đường tự do · data/timetable/train.jsonl · row algorithm:timetable-v1:1000:4

Bằng chứng JSON của audit xếp lịch này là `results/free_check.json` (mask=last). File `results/mask_audit.json` là ví dụ đối chiếu LogiX A-0002 với mode=everything, không phải cấu hình train xếp lịch; giữ nguyên file gốc để phân biệt hai phép audit.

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

Dữ liệu train gồm 303 dòng (`300` lịch tham chiếu thuật toán và `3` mẫu pilot Gemma đã khử trùng), p50/p95/max là `398/398/449` token, audit báo skipped=0 ở `max_length=2048`. Với `--mask last`, chỉ JSON lịch assistant và `<|im_end|>` mang loss (`100/398` token ở dòng mẫu, `25.22%` toàn tập); prompt và tiền tố thinking bị mask. Nhiệm vụ không có lượt tool, nên không có tool result nào mang loss. Audit prompt đầy đủ có exact/near/group=`0/60/0`, còn kiểm tra fingerprint không thấy đề trùng giữa train/dev. Sau bỏ đoạn luật chung và chuẩn hóa JSON đề vẫn còn `11/60` đề gần trùng nội dung; đã đối chiếu các khác biệt sĩ số/giảng viên và ghi giới hạn trong DATA_CARD, không quy toàn bộ cảnh báo cho template.
