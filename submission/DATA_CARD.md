# Data card bài toán xếp lịch học

Đường tự do Lab 21: sinh lịch học dưới dạng một mảng JSON, chấm bằng các ràng buộc của môi trường Day 19. Đã nghiệm thu dataset Người 1 và kết quả CP1–CP4 Người 3 bàn giao trên `main`: 303 mẫu train, 60 đề dev và 10 đề calibration. Số liệu dưới đây lấy từ `data/timetable/{stats,manifest}.json`, `results/free_check.json`, `results/compare.json` và các trials đã lưu; không sinh lại dữ liệu hoặc chạy lại model trong đợt nghiệm thu.

## Dữ liệu train

- **Nguồn:** 300 lịch tham chiếu từ `make_task_with_reference`, ghi `source=algorithm_reference`, và 3 output pilot Gemma 3 4B, ghi `source=pilot_model` cùng model/settings/run_id. Lịch thuật toán không được tính là output do model sinh.
- **Quyền dùng:** tái sử dụng bài xếp lịch synthetic của chính nhóm trong Lab 19/21 theo quyết định của nhóm. Repo nguồn chưa có file LICENSE trong checkout đã kiểm tra; không tuyên bố có giấy phép công khai hoặc quyền tái phân phối của bên thứ ba. Trước khi công bố dataset ra ngoài nhóm, cần xác nhận quyền dùng các thành phần và khai giấy phép cụ thể.
- **Số example và token:** audit 303 example → 303 row, p50/p95/max = 398/398/449 token, supervised share = 0.2522 (25,22%), skipped = 0 ở `max_length=2048`, theo `results/free_check.json`. Output train đã lưu trong [notebook Colab](../notebooks/Lab21_colab.ipynb) xác nhận 303 row, 10.092.544 tham số trainable và thời gian 1,4 phút, khớp REPORT; đây là kiểm log đã có, không chạy train lại.
- **Làm sạch:** chấm lại 30 lượt pilot bằng verifier `1.1.0`: 7 PASS, 23 FAIL; loại 4 cặp đề–lịch trùng trong các lượt PASS, giữ 3 mẫu. Cả 303 target SFT đã được nghiệm thu lại là PASS. Fingerprint nội dung đề bỏ seed/task_id và chuẩn hóa thứ tự lớp/phòng/giờ; không có fingerprint hay group chung giữa train, dev và calibration. Hash SHA-256 các JSONL khớp `stats.json`, thứ tự train/dev khớp manifest.
- **Rà soát mẫu:** đã đọc và kiểm 10 mẫu PASS, gồm 7 mẫu thuật toán trải từ seed 1000 đến 1299 và cả 3 mẫu pilot seed 2, 4, 5. Kiểm đủ lớp/ID, sức chứa, phòng–giờ và giảng viên–giờ; có mẫu vừa đủ sức chứa. Danh sách và cách chọn ở [biên bản nghiệm thu Người 2](../docs/person2-timetable-handoff.md#nghiệm-thu-dữ-liệu-và-kết-quả-tích-hợp).

## Benchmark

- **Đo gì:** model trả đúng định dạng và tạo lịch thỏa đủ lớp, ID hợp lệ, sức chứa phòng, không trùng phòng/giờ và không trùng giảng viên/giờ. Mọi lịch hợp lệ đều được chấp nhận, không cần khớp một lịch tham chiếu hoặc thứ tự lớp cố định.
- **Nguồn và số item:** `data/timetable/dev.jsonl` gồm 60 đề, đánh giá đủ 60 đề ở HF; GGUF chạy lại 20 đề đầu theo thứ tự benchmark. Cả hai dạng GGUF dùng đúng slice đã có điểm HF và cùng k=3. Fixture trong `tests/fixtures/` chỉ là dữ liệu kiểm thử, không phải benchmark model.
- **Scorer và ngưỡng:** `benchmarks/timetable.py:score(item, reply)` trả `verify(item['task'], reply.text).passed`. Lab 21 chuyển bool thành 0/1, PASS khi score ≥ 1 theo ngưỡng mặc định. `k=3` trong phép đo chính; pass^3 đòi cả ba lượt đều đạt. Cùng scorer dùng trước và sau export GGUF.
- **Held-out và gần trùng:** loader xác nhận `id = group = task.task_id`, ID duy nhất, seed nguyên và không có field đưa target vào prompt. Audit prompt đầy đủ cho exact/near/group = **0/60/0**. Khi bỏ luật chung, sắp lớp/phòng theo ID, sắp slots và sort key JSON, rồi đo cùng ngưỡng ≥60% cụm 8 từ, còn **0/11/0**. Cả 11 cặp được Người 1 ghi trong [HANDOFF](../data/timetable/HANDOFF.md#đối-chiếu-trước-train) đã kiểm chéo: khác sĩ số hoặc giảng viên ở 1–2 lớp, không phải đề trùng hoàn toàn, nhưng vẫn là các biến thể rất gần nhau. Không giải thích toàn bộ near=60 chỉ bằng template. Giữ nguyên dataset và số đo đã chạy, khai rõ nguy cơ đánh giá lạc quan trên phân bố hẹp; chưa có benchmark tách biệt mạnh hơn để kết luận khả năng tổng quát.
- **Phạm vi:** phiên bản đề gốc dùng 4 lớp, 2 phòng, 3 giờ cố định. Generator có thiên lệch lớp cần phòng lớn và giảng viên dùng chung; kết quả trên phân bố này không chứng minh khả năng xếp lịch thực tế hoặc tổng quát sang nhiều phòng, tuần học, thời lượng và sở thích.

## Scorer có thể sai hoặc bỏ sót gì

- Output có markdown fence, lời dẫn/kết, key trùng, thêm key hoặc ID có khoảng trắng khác đề bị FAIL dù người đọc có thể hiểu lịch. Đây là contract JSON nghiêm của Day 19, không phải thước đo khả năng diễn giải ngôn ngữ.
- Scorer không tự sửa JSON, không khớp với đáp án duy nhất, không chấm tính tối ưu, mức hài lòng hay ràng buộc ngoài bốn luật. `reply.text` là text backend Lab 21 đưa vào scorer, không phải toàn bộ token thô trước bước xử lý của backend.
- Đề bị hỏng cấu trúc gây `ValueError` trước khi chấm output; file thiếu/lỗi hoặc ID trùng dừng tải benchmark. Đây là lỗi hạ tầng, không được tính là model FAIL. Kiểm cấu trúc không chứng minh đề có lời giải; Người 1 phải kiểm tính khả thi khi sinh đề.
- Loader kiểm prompt không rỗng nhưng không tự chứng minh prompt mô tả đúng `task`. Đợt nghiệm thu đã đối chiếu riêng toàn bộ prompt train/dev với luật và dữ liệu đề; nội dung khớp sau khi bỏ khác biệt thứ tự key JSON. Việc chỉ so text với một lần render lại có thể báo khác do key của task đã được sort khi lưu JSONL.
- Khi một lịch vi phạm nhiều luật, verifier báo lỗi đầu tiên theo thứ tự kiểm; đếm reason_code không đại diện cho toàn bộ lỗi trong lịch. Reason_code được cung cấp bởi verifier; evaluator chuẩn lưu điểm/PASS, không tự lưu phân bố reason_code. Preview `answer` trong trials bị cắt ở 400 ký tự; muốn chấm lại chính xác cần lưu đầy đủ Reply.text khi chạy, không dùng preview bị cắt.

## Regression

Đã đo LogiX SQL trên cùng 60 đề, cùng k=3 và prompt few-shot: pass^3 của base = 0.1333, adapter = 0.0000, delta = −0.1333, theo `results/compare.json`. Các lượt chạy và tổng hợp khớp trials đã lưu. Đây là suy giảm rõ trong phép đo này; không dùng pass rate Gemma Day 19 có constrained decoding làm baseline Qwen3-0.6B.

## Nguồn bằng chứng mask audit

`results/free_check.json` và `submission/mask_audit.md` là audit chính cho dữ liệu xếp lịch: mask=last, 303 row, supervised share=25,22%. `results/mask_audit.json` là ví dụ đối chiếu LogiX A-0002, mode=everything, 1194/1194 token mang loss; không phải cấu hình train xếp lịch và không dùng làm bằng chứng rằng train xếp lịch tính loss trên toàn prompt. Giữ nguyên cả hai file JSON đã được Người 3 xuất.

## Nguồn code và thay đổi verifier

Nguồn: repo `Basrot/K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab`, commit `dbe2bf1e57e4ba470687d02c555d5aeec40640e7`, `src/verifier.py` phiên bản `1.0.0`, cùng 9 fixture trong `tests/fixtures/verifier_cases.jsonl`.

Verifier Day 21 phiên bản `1.1.0` đứng độc lập trong `timetable/verifier.py`: bỏ phụ thuộc import `src.contracts`, giữ Verdict bất biến, kiểm task đầu vào trước khi chấm, từ chối hằng JSON không chuẩn và xử lý JSON lồng quá sâu thành INVALID_OUTPUT. Bốn luật, mức nghiêm định dạng và thứ tự các nhóm lỗi trên đề hợp lệ được giữ; test đối chiếu lại toàn bộ fixture Day 19.
