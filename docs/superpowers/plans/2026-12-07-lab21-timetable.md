# Kế hoạch triển khai Lab 21 cho nhóm 3 người

Phần verifier, benchmark và nghiệm thu tích hợp của Người 2 đã hoàn thành. Dữ liệu và kết quả CP1–CP4 của Người 1/3 đã có trên main; các mục chưa đánh dấu là bước còn cần bằng chứng hoặc xác nhận của thành viên phụ trách, không mặc định rằng mọi mục đó chưa được chạy.

**Goal:** Dùng bài toán xếp lịch Day 19 để đo Qwen3-0.6B sau LoRA SFT so với base có prompt tốt nhất, rồi kiểm tra regression và GGUF.

**Architecture:** Đi đường tự do của Lab 21. Đưa bộ sinh đề và verifier Day 19 vào package riêng trong repo Day 21; sinh dữ liệu có kiểm, chuyển thành chat examples và chấm bằng verifier qua benchmark Python. Giữ các bước train, evaluate và export có sẵn của Lab 21.

**Tech Stack:** Python, bộ sinh/verifier dùng thư viện chuẩn, pytest, Transformers, PEFT/LoRA và llama.cpp theo requirements cùng notebook của repo; chạy GPU trên Colab T4.

**Spec:** Yêu cầu nhóm giữ đề tài xếp lịch Day 19; `README.md` mục Đường tự do, `RUBRIC.md`, `CHECKPOINTS.md`, `RULES.md`, `SUBMISSION.md`; code nguồn tại repo anh em `../K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab/src/`.

## Phạm vi và quyết định đề xuất

- Giữ nhiệm vụ một lượt: đề gồm lớp, phòng, giờ; model sinh một mảng JSON lịch hoàn chỉnh. Không cần giả lập tool-call.
- Giữ bốn luật Day 19: đủ và không lặp lớp, ID hợp lệ; đủ sức chứa; không trùng phòng/giờ; không trùng giảng viên/giờ.
- Đợt chính giữ 4 lớp, 2 phòng, 3 giờ. Bài 5–6 lớp chỉ là kiểm tra mở rộng riêng sau khi hoàn thành phần bắt buộc.
- Dùng Qwen/Qwen3-0.6B, giữ model cố định cho base, adapter và export. Gemma là nguồn pilot, không phải model baseline của thí nghiệm này.
- Nhóm có thể chọn sinh thêm bằng Gemma rồi lọc, nhưng pilot chỉ đạt 7/30 lượt và còn 3 cặp đề–lời giải khác nhau. Đề xuất nguồn chính là lịch tham chiếu thuật toán từ `make_task_with_reference`, tất cả phải qua verifier; bổ sung pilot PASS sau khử trùng. Không gọi lịch thuật toán là output model.
- Những số lượng và seed dưới đây là cấu hình dự kiến, không phải kết quả đã chạy. Trạng thái triển khai được cập nhật theo từng checklist.

## Global Constraints

- LoRA khởi đầu: r=16, alpha=32, target=all-linear, lr=2e-4, epochs=1, mask=last, max-length=2048.
- Mọi output train phải PASS với cùng phiên bản verifier; output FAIL giữ riêng để phân tích, không làm đáp án SFT đúng.
- Mọi biến thể và lượt thử cùng task phải cùng split. Tách trước khi sinh đáp án; held-out không được chọn dựa trên model PASS hay FAIL.
- Base zero-shot và few-shot 4 ví dụ train; adapter zero-shot. Cùng item IDs, k=3, temperature=0.7, max-new=512.
- Không sử dụng số liệu 23,3% của Gemma có constrained decoding làm baseline Qwen.
- Không thêm JSON schema cưỡng chế riêng cho một nhánh. Dùng backend chuẩn của Lab 21 cho cả base và adapter; prompt train/inference cùng contract.
- Regression mặc định LogiX SQL. GGUF chạy lại cùng scorer, cùng k và đúng dev slice đã có số liệu HF.
- Mọi số trong REPORT lấy từ results; công cụ AI được ghi rõ. Adapter/GGUF nộp bằng link, không commit weights.

## Review Focus

1. Hai lịch khác nhau cùng hợp lệ đều phải PASS; không dùng scorer exact/json so với một lịch mẫu.
2. JSON lỗi, key trùng, thêm văn bản hoặc markdown fence, ID lạ, thiếu/lặp lớp phải FAIL theo contract nghiêm của Day 19; không tự sửa output trước khi chấm.
3. Cùng đề đổi thứ tự hoặc cùng biến thể không được lọt sang hai split; seed khác nhau chưa đủ chứng minh đề khác nhau.
4. Gần trùng do prompt luật dùng chung cần phân biệt với trùng nội dung đề bằng bằng chứng bổ sung, không xoá cảnh báo mặc định.
5. Dòng quá dài bị bỏ qua phải được thống kê; output hết token tính theo output thực nhận, không được âm thầm chạy lại chỉ các lượt FAIL.

## Phân công và quyền sửa file

| Người | Vai trò chính | File phụ trách | Bàn giao |
|---|---|---|---|
| Người 1 | Dữ liệu và chống leakage | `timetable/contracts.py`, `timetable/tasks.py`, `tools/prepare_timetable.py`, `data/timetable/`, `tests/test_timetable_data.py` | Bộ sinh tái lập, train/dev đã đóng băng, provenance và thống kê |
| Người 2 | Verifier và benchmark | `timetable/verifier.py`, `benchmarks/timetable.py`, `tests/test_timetable_bench.py`, `submission/DATA_CARD.md` | Chấm đúng luật, benchmark load/score, red-team và mô tả giới hạn |
| Người 3 | Tích hợp, train, đánh giá, export | `timetable/__init__.py`, `notebooks/Lab21_colab.ipynb`, adapter/GGUF links, `results/`, `submission/mask_audit.md`, `submission/REPORT.md` | CP1–CP4 và báo cáo có số liệu thật |

Người 3 tích hợp; Người 1 và 2 cung cấp nội dung dữ liệu/scorer cho REPORT. Mỗi người tự điền đóng góp trong TEAM.md. Chỉ một người ghi results trong mỗi đợt chạy; lưu bản smoke riêng trước khi chạy chính thức. Không đổi file người khác đang phụ trách nếu chưa thống nhất giao diện.

## Hợp đồng dữ liệu và giao diện bàn giao

Package `timetable/` là bản sao có ghi nguồn của module Day 19 cần thiết; sửa import sang package này để repo Day 21 chạy độc lập trên Colab. Không phụ thuộc đường dẫn tuyệt đối máy cá nhân hoặc import `src` từ repo anh em. Ghi commit nguồn, phiên bản verifier và các thay đổi import trong `data/timetable/README.md` khi triển khai; kiểm tra quyền dùng trước khi phân phối lại.

Giao diện giữ nguyên:

```python
make_task(seed: int, *, n_classes: int = 4) -> Task
make_task_with_reference(seed: int, *, n_classes: int = 4) -> tuple[Task, list[Assignment]]
render_prompt(task: Task) -> str
verify(task: Task, raw_output: str) -> Verdict  # Verdict.passed: bool
```

Train `data/timetable/train.jsonl`: mỗi dòng có `id` riêng, `group=task_id`, `messages=[user(prompt), assistant(raw_output)]`, và metadata `task`, `source`, `seed`, `verifier_version`. Mẫu pilot thêm run_id/model/settings; mẫu thuật toán ghi source=algorithm_reference. Bộ nạp Lab 21 có thể bỏ metadata trong lúc train; file nguồn và manifest vẫn giữ để truy vết.

Dev `data/timetable/dev.jsonl`: mỗi dòng có `id=task_id`, `group=task_id`, `task` đầy đủ và `prompt=render_prompt(task)`; không đưa đáp án assistant vào messages. Không cần một đáp án chuẩn để so khớp.

Benchmark `benchmarks/timetable.py` cung cấp:

```python
load() -> list[dict]  # đọc dev.jsonl bằng đường dẫn tương đối file/repo, thứ tự ổn định
score(item: dict, reply) -> bool  # verify(item['task'], reply.text).passed
```

`reply` là `labkit.generate.Reply`, không phải chuỗi thuần. Adapter nối verifier nhận `reply.text`, không bóc JSON hay sửa lịch. Các lỗi nội dung trả FAIL; lỗi import, file thiếu hay task hỏng phải báo lỗi để sửa, không nuốt thành một lượt model FAIL. Không cần `episode()` cho bài một lượt. Package init do Người 3 tạo ngay khi bắt đầu để hai người còn lại có thể import.

### Task 1: Đóng băng cấu trúc và thử tích hợp nhỏ

**Owner:** Người 3 phối hợp Người 1 và Người 2. **Files:** package `timetable/`, notebook, dữ liệu mẫu tạm, bài kiểm thử tương ứng.

- [ ] Người 3 kiểm tra GPU T4, cài requirements và chạy `python -m pytest -q tests` làm mốc trước thay đổi; lưu trạng thái thực tế.
- [ ] Người 1 đưa 2 đề cùng đáp án hợp lệ vào hợp đồng trên; Người 2 đưa scorer chạy được trên 2 đề đó.
- [ ] Chạy thử audit với 2 mẫu và kiểm prefix train/inference, phần user không mang loss, toàn bộ JSON assistant có loss. Bài này không có tool; không áp dụng máy móc kỳ vọng loss chỉ chiếm 1–5% của LogiX nhiều lượt.
- [ ] Kiểm tra một output Qwen và số token, thử cả prompt có 4 examples. Kiểm tokenizer/context trước khi đóng băng max-length=2048 và max-new=512; nếu phải đổi thì đổi trước run chính, nhất quán các bước và ghi lại.
- [ ] Chốt contract trong repo bằng một commit; các task sau tham chiếu phiên bản này.

**Nghiệm thu:** repo Day 21 import độc lập, mẫu JSON đúng schema và audit đọc được trước khi sinh hàng trăm mẫu.

### Task 2: Mở rộng dữ liệu có kiểm và tách held-out

**Owner:** Người 1. **Create:** `tools/prepare_timetable.py`, `data/timetable/{train,dev}.jsonl`, `data/timetable/{manifest,stats}.json`, `data/timetable/README.md`, `tests/test_timetable_data.py`. **Consumes:** generator/verifier; **Produces:** các file trong hợp đồng.

- [ ] Viết test trước: cùng seed tái lập đề/lời giải; lịch tham chiếu PASS; trùng bản ghi bị loại; cùng group không nằm hai split; cùng đề đổi thứ tự được nhận ra là trùng. Chạy test để xác nhận phát hiện thành phần còn thiếu.
- [ ] Đặt CLI `python tools/prepare_timetable.py --out data/timetable`. Khởi đầu 300 đề train từ seed 1000–1299 và 60 đề dev từ 2000–2059; dùng 10 đề hiệu chỉnh riêng 3000–3009 cho smoke/thử prompt. Nếu phát hiện đề trùng, lấy seed tiếp theo trong dải cùng split và ghi manifest để đạt số lượng sau khử trùng; không đụng dải split khác.
- [ ] Sinh một lịch tham chiếu cho mỗi đề train, serialize JSON và gọi verifier. Không chỉ tin vào generator; nếu reference FAIL thì dừng để điều tra. Dev giữ tất cả đề hợp lệ đã chọn, không lọc theo khả năng model giải.
- [ ] Đọc lại 7 dòng pilot bằng verifier thống nhất, khử trùng cặp đề–lịch theo thứ tự class_id, bổ sung tối đa 3 cặp khác nhau hiện có vào train. Không đưa 23 FAIL làm đáp án đúng. Giữ pilot gốc và source để đối chiếu.
- [ ] Fingerprint đề bằng dữ liệu công khai được chuẩn hóa: sắp lớp theo ID, phòng theo ID, slots ổn định; bỏ seed/task_id trước hash. Bất kỳ augmentation nào sau này kế thừa group của đề gốc.
- [ ] Đo phân bố sức chứa, số giảng viên và dạng xung đột; đọc bằng mắt ít nhất 10 mẫu PASS. Nêu thiên lệch generator Day 19: phòng/giờ cố định, lớp đầu sinh thường cần phòng lớn và hai lớp đầu chung giảng viên. Chỉ kết luận trong phạm vi phân bố này.
- [ ] Xuất manifest gồm IDs, seed, fingerprint, nguồn, phiên bản generator/verifier và hash file. Báo số dòng trước/sau lọc/loại trùng, số task mỗi split; không ghi số lượng dự kiến thành số đã đo.
- [ ] Chạy `python -m pytest -q tests/test_timetable_data.py`; chạy lại lệnh chuẩn bị để kiểm tra đầu ra tái lập, không nhân đôi mẫu. Commit task khi đạt nghiệm thu.

**Nghiệm thu:** mục tiêu 300 đề train mới + tối đa 3 mẫu pilot khác nhau, 60 đề dev; mọi mẫu train PASS; group và fingerprint train/dev không giao nhau. `data/timetable/` tránh thư mục `data/custom/` đang bị gitignore; chỉ commit dữ liệu synthetic được phép chia sẻ.

### Task 3: Nối verifier và kiểm tra scorer

**Owner:** Người 2. **Create:** `timetable/verifier.py`, `benchmarks/timetable.py`, `tests/test_timetable_bench.py`. **Modify:** `submission/DATA_CARD.md`. **Consumes:** hợp đồng dataset và Task; **Produces:** `load()` và `score()` dùng cho cả HF/GGUF.

Trạng thái phần Người 2: đã triển khai verifier 1.1.0 và benchmark, có kiểm thử và review độc lập; đã nghiệm thu dataset, 10 mẫu PASS, các cặp gần trùng và kết quả Người 3 bàn giao. Bằng chứng ở [biên bản Người 2](../../person2-timetable-handoff.md#nghiệm-thu-dữ-liệu-và-kết-quả-tích-hợp).

- [x] Viết test trước cho hai lịch khác nhau cùng hợp lệ đều PASS, lịch đổi thứ tự lớp vẫn PASS. Đưa các ca red-team Day 19 sang kiểm thử package mới.
- [x] Thêm ca thiếu/lặp lớp, phòng thiếu chỗ, trùng phòng, trùng giảng viên, ID lạ, output rỗng, JSON lỗi/key trùng/thừa văn bản/fence và output bị cắt. Tất cả phải FAIL đúng contract; thêm ca Reply.text được truyền vào verifier và lỗi hạ tầng không bị nuốt.
- [x] Đưa verifier vào package độc lập, ghi nguồn và thay đổi; giữ bốn luật trên đề hợp lệ, bổ sung kiểm dữ liệu đề hỏng trước khi chấm. Cài benchmark theo giao diện load/score phía trên. Load trả ID duy nhất, cùng thứ tự ở mọi lần chạy.
- [x] Chạy test riêng phần Người 2 và toàn bộ suite; sau tích hợp đạt 112 passed, 2 skipped do thiếu transformers cho tokenizer thật.
- [x] Rà soát 10 mẫu PASS từ dữ liệu Người 1 bàn giao: 7 mẫu thuật toán và 3 mẫu pilot; đối chiếu từng lớp/phòng/giờ và đủ bốn luật, ghi biên bản. Không ghi nhận cuộc kiểm tra trực tiếp chung nếu chưa diễn ra.
- [x] Hoàn thiện DATA_CARD bằng stats/audit/trials đã có, ghi rõ nguồn/quyền dùng, scorer, số liệu và giới hạn; không tự gán license hoặc kết quả mới.

**Nghiệm thu:** cả test đối kháng và lịch hợp lệ thay thế đều chấm đúng; benchmark không yêu cầu khớp một lời giải duy nhất.

### Task 4: Audit leakage và đóng băng trước train

**Owner:** Người 1 + Người 2 kiểm chéo, Người 3 chạy audit. **Files:** `results/free_check.json`, manifest/stats, DATA_CARD, mask audit.

- [x] Đối chiếu audit do Người 3 chạy trên train/benchmark thật trong free_check.json; dữ liệu dùng split theo manifest, benchmark giữ task cho verifier. Phân biệt audit xếp lịch với ví dụ LogiX mode=everything.
- [x] Kiểm lại exact/near/group=0/60/0, không giao fingerprint; tái hiện near nội dung chuẩn hóa=11/60 và kiểm các khác biệt sĩ số/giảng viên. Đã ghi giới hạn trong DATA_CARD/REPORT, giữ nguyên dataset và số đo đã chạy.
- [ ] Chạy `python -m pytest -q tests/test_timetable_data.py tests/test_timetable_bench.py`; khóa dataset, prompt, scorer, seeds, dev order và danh sách few-shot trước run chính.

**Nghiệm thu:** exact và cùng nhóm bằng 0; fingerprint đề không giao nhau; near đã được rà soát và ghi rõ nguyên nhân. Không đổi train/scorer để sửa điểm sau khi xem kết quả chính.

### Task 5: Train và so sánh công bằng

**Owner:** Người 3; Người 1 kiểm số dòng, Người 2 kiểm lượt FAIL. **Files:** adapter, results, mask audit và REPORT.

- [ ] Chạy smoke 32 dòng, kiểm metadata số dòng bị skip/quá dài. Sửa vấn đề pipeline trước run chính; ghi token p50/p95 và phần loss thực đo. Không chạy tiếp nếu âm thầm mất phần lớn dữ liệu.
- [ ] Train một cấu hình đã chốt; lưu config, GPU, thời gian, seed, dataset hash, trainable params và số dòng thực dùng. Không chọn adapter theo loss.
- [ ] Đo thời gian ở calibration trước run chính. Mục tiêu chấm 60 đề, mỗi nhánh 3 lượt. Nếu không vừa ngân sách, chốt trước run chính 20 đề đầu đã cố định bằng `--limit 20`, áp dụng cả base và adapter và ghi rõ phạm vi. Không chọn đề dễ dựa trên kết quả.
- [ ] Base chạy zero và few (4 ví dụ train); adapter zero. Dùng `--data` tường minh để chắc chắn có few-shot, vì train đặt ngoài đường dẫn mặc định. Regression dùng LogiX SQL cùng prompt few-shot cho cả base và adapter.
- [x] Kiểm tra task_ids/k/cấu hình thực lưu trong từng run, tính lại pass^3, pass^1 và token/solved từ trials. REPORT giữ base prompt tốt nhất và adapter, regression; run không có PASS giữ token/solved=null.
- [ ] Đọc lỗi mẫu từ mỗi nhánh; phân biệt JSON, sức chứa và xung đột. Nhận xét do thành viên hiểu và viết; không suy từ loss rằng adapter tốt hơn. Lưu snapshot results nếu có chạy lại để tránh mất số liệu chính.

**Nghiệm thu:** đủ base zero/few, adapted zero, hai run SQL, cùng ID và k trong từng phép so sánh; nhãn live chính xác; REPORT khớp JSON.

### Task 6: Export, chạy lại và hoàn thiện nộp bài

**Owner:** Người 3; Người 1 kiểm hash/slice, Người 2 kiểm scorer và REPORT.

- [ ] Dùng Colab/Linux cho export theo repo; chuẩn bị llama.cpp trước giờ lab và thử khởi động server. Chốt slice tối đa 20 đề đầu thuộc đúng benchmark đã chấm HF.
- [ ] Merge, xuất GGUF f16 và Q4_K_M trước; Q8_0 thêm nếu còn thời gian. Hai định dạng đã đủ tạo phép so sánh round-trip. Dùng cùng k=3, max-new=512 và temperature=0.7 mặc định của custom evaluator.
- [x] Đối chiếu task IDs, k và số pass từng task HF trên đúng 20 đề đầu với GGUF; kết quả export ghi template_in_gguf=true. Không so điểm HF 60 đề trực tiếp với GGUF 20 đề.
- [ ] Chạy toàn bộ tests sau thay đổi và `python verify.py`. Đây là kiểm deliverable, không thay thế rà soát scorer, leakage hay tính lại số liệu.
- [ ] Điền REPORT, DATA_CARD và TEAM; upload adapter/GGUF, kiểm link truy cập được, ghi nguồn/AI và giới hạn. Mỗi cá nhân tự nộp repo lên LMS theo SUBMISSION.md.

**Nghiệm thu:** `results/export.json` có HF và GGUF được chạy thật trên cùng slice; đủ deliverables, không còn placeholder, số liệu truy được về từng lượt.

## Bộ lệnh dự kiến sau khi triển khai Task 1–4

Các lệnh dưới đây chạy trên Colab/Linux từ repo Day 21 để tái lập. Benchmark, công cụ chuẩn bị dữ liệu, dataset và kết quả CP1–CP4 đã có; đợt nghiệm thu Người 2 chỉ đọc lại dữ liệu/kết quả, không chạy lại model. Một dòng là một lệnh; không chạy bước sau nếu bước trước chưa nghiệm thu.

```bash
python tools/prepare_timetable.py --out data/timetable
python -m pytest -q tests/test_timetable_data.py tests/test_timetable_bench.py
python steps/1_mask_audit.py --data data/timetable/train.jsonl --bench benchmarks/timetable.py --max-length 2048
python steps/2_train.py --data data/timetable/train.jsonl --out adapters/timetable-lora --max-length 2048 --smoke
python steps/2_train.py --data data/timetable/train.jsonl --out adapters/timetable-lora --max-length 2048 --r 16 --alpha 32 --lr 2e-4 --epochs 1
python steps/3_compare.py --data data/timetable/train.jsonl --adapter adapters/timetable-lora --bench benchmarks/timetable.py --k 3 --shots 4 --temperature 0.7 --max-new 512 --regress logix-sql
python steps/4_export.py --adapter adapters/timetable-lora --bench benchmarks/timetable.py --limit 20 --k 3 --max-new 512 --quants Q4_K_M
python -m pytest -q tests
python verify.py
```

Nếu chốt dev slice nhỏ cho CP3, thêm `--limit 20` vào lệnh compare trước run chính. Export không được đòi ID mà run HF trước đó chưa chấm. Không thay lệnh bằng `--scorer json`: benchmark Python đã gọi verifier.

## Tiến độ và phụ thuộc

**Trước buổi lab:** hoàn thành Task 1–4, môi trường GPU, tải model và chuẩn bị llama.cpp. Người 1 làm dữ liệu và Người 2 làm scorer đồng thời sau khi chốt contract; Người 3 chuẩn bị Colab và kiểm tích hợp. Chỉ train chính sau khi cả dữ liệu lẫn scorer được nghiệm thu.

| Thời gian trong 105 phút | Người 1 | Người 2 | Người 3 |
|---|---|---|---|
| 0–15 phút, CP1 | Kiểm manifest/split và số dòng | Đọc mask, xác nhận scorer | Chạy audit và smoke |
| 15–60 phút, CP2 | Bổ sung thống kê vào DATA_CARD | Hoàn thiện scorer limits/red-team | Train, lưu adapter và metadata |
| 60–85 phút, CP3 | Kiểm cùng IDs, k, overlap | Đọc lỗi và kiểm regression | Chạy base zero/few, adapter zero và SQL |
| 85–105 phút, CP4 | Kiểm đúng dev slice | Đối chiếu bảng và nhận xét | Export f16/Q4, chạy lại, lưu results |
| Sau phiên, trước hạn nộp | Kiểm nguồn/quyền dùng và TEAM | Soát DATA_CARD/REPORT | Link weights, verify.py, repo nộp |

Các mốc là ngân sách làm việc, không bảo đảm thời gian inference. Đo thử trước buổi để biết có cần 20 đề hay không. Chưa đủ dữ liệu hoặc chưa chạy được thì ghi đúng tình trạng, không điền số giả.

## Khi gặp trở ngại

- Thiếu GPU: chuyển train/export sang Colab T4 sớm. Adapter recorded LogiX của GV không đại diện cho adapter xếp lịch; không dùng nó rồi kết luận đã fine-tune xếp lịch. Nếu thiếu run thì ghi phần chưa hoàn thành.
- OOM: giảm batch train bằng `--batch 1`, eval bằng `--batch 4`; giữ dữ liệu, task IDs, k và cấu hình đo còn lại. Lưu mọi thay đổi thực tế.
- Không đủ thời gian: bỏ bonus và Q8 trước; dùng slice đã chốt; không bỏ few-shot hoặc giảm k riêng một nhánh. Nếu phần bắt buộc vẫn chưa chạy, báo rõ hạn chế.
- Base hoặc adapter đều rất yếu: kiểm output mẫu và lỗi pipeline; kết quả thấp tự nó không phải lỗi để nới verifier. Thay đổi độ khó/prompt sau run chính là thí nghiệm mới, lưu riêng.
- Cần tăng đa dạng generator: làm phiên bản mới và test riêng trước khi đóng băng dữ liệu; không trộn ngầm kết quả của hai phân bố vào một bảng.

## Checklist bàn giao cuối

- [ ] Người 1 xác nhận train/dev manifest, provenance, khử trùng và kiểm held-out.
- [x] Người 2 xác nhận verifier/scorer, ca đối kháng và giới hạn DATA_CARD.
- [ ] Người 3 xác nhận mask audit, config train, compare/regression và export có bằng chứng thật.
- [ ] Cả nhóm kiểm REPORT khớp results, hiểu pass^3 và token/solved, điền TEAM, link weights và nộp LMS.
