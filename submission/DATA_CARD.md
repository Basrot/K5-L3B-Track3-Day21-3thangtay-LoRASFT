# Data card bài toán xếp lịch học

Đường tự do Lab 21: sinh lịch học dưới dạng một mảng JSON, chấm bằng các ràng buộc của môi trường Day 19. Phần verifier và benchmark đã triển khai; dataset mở rộng, thống kê token, overlap và kết quả model còn chờ Người 1 và Người 3 chạy. Các số lượng mục tiêu trong kế hoạch không phải số liệu thực nghiệm.

## Dữ liệu train

- **Nguồn dự kiến:** bộ sinh `make_task_with_reference` của nhóm Day 19, sinh lịch tham chiếu thuật toán rồi kiểm bằng verifier; bổ sung các output Gemma 3 4B pilot đã PASS sau khi chấm lại và khử trùng. Mẫu thuật toán phải ghi `source=algorithm_reference`; mẫu model giữ model/settings/run_id. Không gộp hai nguồn thành dữ liệu do model sinh.
- **Quyền dùng:** tái sử dụng bài xếp lịch synthetic của chính nhóm trong Lab 19/21 theo quyết định của nhóm. Repo nguồn chưa có file LICENSE trong checkout đã kiểm tra; không tuyên bố có giấy phép công khai hoặc quyền tái phân phối của bên thứ ba. Trước khi công bố dataset ra ngoài nhóm, cần xác nhận quyền dùng các thành phần và khai giấy phép cụ thể.
- **Số example, số row, token p50/p95, share mang loss:** chưa đo trên dataset mở rộng. Người 1 ghi số dòng trước/sau lọc và khử trùng; Người 3 bổ sung số dòng thực train, dòng bị skip và thống kê tokenizer từ audit/train. Không dùng 7 dòng pilot như 7 ví dụ độc lập: kiểm tra pilot hiện có chỉ còn 3 cặp đề–lịch khác nhau sau chuẩn hóa thứ tự lớp.
- **Làm sạch theo kế hoạch:** chấm mọi output bằng verifier `1.1.0`, chỉ giữ PASS làm target SFT; giữ FAIL riêng để phân tích. Loại trùng cặp đề–lịch, gom biến thể theo task, tách train/dev trước khi sinh target và kiểm fingerprint nội dung đề ngoài `task_id`/seed.

## Benchmark

- **Đo gì:** model trả đúng định dạng và tạo lịch thỏa đủ lớp, ID hợp lệ, sức chứa phòng, không trùng phòng/giờ và không trùng giảng viên/giờ. Mọi lịch hợp lệ đều được chấp nhận, không cần khớp một lịch tham chiếu hoặc thứ tự lớp cố định.
- **Nguồn và số item:** `data/timetable/dev.jsonl` do Người 1 bàn giao; chưa có trong nhánh triển khai Người 2. Mục tiêu kế hoạch là 60 đề; số thực tế và dev slice được đo phải lấy từ manifest và kết quả chạy. Fixture trong `tests/fixtures/` chỉ là dữ liệu kiểm thử, không phải benchmark model.
- **Scorer và ngưỡng:** `benchmarks/timetable.py:score(item, reply)` trả `verify(item['task'], reply.text).passed`. Lab 21 chuyển bool thành 0/1, PASS khi score ≥ 1 theo ngưỡng mặc định. `k=3` trong phép đo chính; pass^3 đòi cả ba lượt đều đạt. Cùng scorer dùng trước và sau export GGUF.
- **Held-out:** contract bắt buộc `id = group = task.task_id`, mỗi ID duy nhất, seed là số nguyên, không có assistant target/reference hoặc field `system` trong item đầu vào. `system` bị chặn vì Lab 21 có thể đưa nội dung đó vào prompt. Loader kiểm hình dạng và ID trong một file, không chứng minh train/dev độc lập. Người 1 và Người 3 phải đo overlap exact/near/group và fingerprint liên split; hiện chưa có số đo. Prompt luật dùng chung có thể gây cảnh báo near; giữ cảnh báo và giải thích bằng kiểm nội dung đề, không xóa thống kê mặc định.
- **Phạm vi:** phiên bản đề gốc dùng 4 lớp, 2 phòng, 3 giờ cố định. Generator có thiên lệch lớp cần phòng lớn và giảng viên dùng chung; kết quả trên phân bố này không chứng minh khả năng xếp lịch thực tế hoặc tổng quát sang nhiều phòng, tuần học, thời lượng và sở thích.

## Scorer có thể sai hoặc bỏ sót gì

- Output có markdown fence, lời dẫn/kết, key trùng, thêm key hoặc ID có khoảng trắng khác đề bị FAIL dù người đọc có thể hiểu lịch. Đây là contract JSON nghiêm của Day 19, không phải thước đo khả năng diễn giải ngôn ngữ.
- Scorer không tự sửa JSON, không khớp với đáp án duy nhất, không chấm tính tối ưu, mức hài lòng hay ràng buộc ngoài bốn luật. `reply.text` là text backend Lab 21 đưa vào scorer, không phải toàn bộ token thô trước bước xử lý của backend.
- Đề bị hỏng cấu trúc gây `ValueError` trước khi chấm output; file thiếu/lỗi hoặc ID trùng dừng tải benchmark. Đây là lỗi hạ tầng, không được tính là model FAIL. Kiểm cấu trúc không chứng minh đề có lời giải; Người 1 phải kiểm tính khả thi khi sinh đề.
- Loader kiểm prompt không rỗng nhưng không chứng minh nội dung prompt mô tả đúng `task`. Người 1 phải dùng `render_prompt(task)` và kiểm tương ứng khi xuất dữ liệu. Một prompt sai đề có thể làm phép đo sai dù scorer hoạt động đúng.
- Khi một lịch vi phạm nhiều luật, verifier báo lỗi đầu tiên theo thứ tự kiểm; đếm reason_code không đại diện cho toàn bộ lỗi trong lịch. Reason_code được cung cấp bởi verifier; evaluator chuẩn lưu điểm/PASS, không tự lưu phân bố reason_code. Preview `answer` trong trials bị cắt ở 400 ký tự; muốn chấm lại chính xác cần lưu đầy đủ Reply.text khi chạy, không dùng preview bị cắt.

## Regression

Giữ LogiX SQL mặc định của Lab 21 để đo nhiệm vụ không train, cùng prompt few-shot cho base và adapter. Chưa có adapter hoặc kết quả regression trong phần Người 2. Không lấy pass rate Gemma Day 19 có constrained decoding làm baseline Qwen3-0.6B.

## Nguồn code và thay đổi verifier

Nguồn: repo `Basrot/K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab`, commit `dbe2bf1e57e4ba470687d02c555d5aeec40640e7`, `src/verifier.py` phiên bản `1.0.0`, cùng 9 fixture trong `tests/fixtures/verifier_cases.jsonl`.

Verifier Day 21 phiên bản `1.1.0` đứng độc lập trong `timetable/verifier.py`: bỏ phụ thuộc import `src.contracts`, giữ Verdict bất biến, kiểm task đầu vào trước khi chấm, từ chối hằng JSON không chuẩn và xử lý JSON lồng quá sâu thành INVALID_OUTPUT. Bốn luật, mức nghiêm định dạng và thứ tự các nhóm lỗi trên đề hợp lệ được giữ; test đối chiếu lại toàn bộ fixture Day 19.
