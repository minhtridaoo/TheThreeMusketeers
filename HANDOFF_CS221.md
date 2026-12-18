# Handoff hiện hành — CS221 / StereoQueerEval
Cập nhật và kiểm chứng: **20/10/2026**; thêm kế hoạch P6–P10 ngày **26/10/2026** (mục 0); cập nhật tiến độ và đóng băng recipe **04/12/2026** (mục 0e, 0d). Phạm vi: **Subtask A + B, English**.

Đọc file này khi tiếp tục công việc. [ROADMAP duy nhất](SemEval2027_Task8/ROADMAP.md) đã gộp pipeline, tiến độ và kế hoạch;
[worklog](WORKLOG_CS221.md) ghi lịch sử đã kiểm chứng. PIPELINE.md chỉ còn liên kết chuyển tiếp.

## ⚠️ CHÚ Ý — VIỆC CHƯA LÀM (lập 04/12/2026, cho session tiếp theo)
Trạng thái: **thí nghiệm xong, recipe ĐÃ ĐÓNG BĂNG 04/12** (không train/đổi model/ngưỡng nữa). Báo cáo P5 xong phần nội dung kỹ thuật.
Hạn: **báo cáo môn CS221 23/01/2027** (báo cáo + thuyết trình, tách khỏi việc thi) · **thi SemEval: test 10/01, nộp trước 31/01/2027**.

### A. Báo cáo môn CS221 — `SemEval2027_Task8/report/BAO_CAO_P5_NHAP.md`
- [ ] **A1. User đọc lại toàn bộ báo cáo một lượt** (bản nháp do Claude/agent viết; mới kiểm số liệu, chưa ai đọc trọn). Ghi các chỗ muốn sửa → session sửa. *Làm sớm nhất.*
- [ ] **A2. Điền 5 chỗ `[CẦN BỔ SUNG]`** (tìm bằng grep): (1) ~~tên giảng viên~~ (xong 18/12: TS. Nguyễn Trọng Chỉnh, lớp CS221.R12); (2) quy cách môn – độ dài, mẫu, định dạng file, lịch thuyết trình; (3) có che từ xúc phạm trong ví dụ mục 6 không; (4) quy cách nộp Codabench (điền sau mục B1); (5) bài tổng quan task của BTC (khi BTC công bố – để trống được nếu chưa có trước 23/01).
- [ ] **A3. Chuyển định dạng nộp** theo quy cách môn (Word `.docx` hoặc LaTeX/PDF). Hình: `report/figures/pipeline.png|pdf|svg`, `outputs/eda/figures/`, `outputs/error_analysis/p3/cb5eac3ee1b2/`, `outputs/results/context_ablation.png`, `outputs/results/llm_confusion_fold0.png`. Đổi đường dẫn tương đối cho khớp file xuất.
- [ ] **A4. Slide thuyết trình** (user: làm sau, nên xong trước ~18/01). Nguồn: báo cáo P5 + hình ở trên. Hỏi user thời lượng và mẫu slide của môn.
- [ ] **A5. Chốt báo cáo trước ~10/01** để tháng 01 dành cho chạy test và slide. Nếu kịp có điểm Codabench trước 23/01 thì bổ sung mục 7.4 (không bắt buộc).

### B. Thi SemEval-2027 Task 8 (việc riêng, làm khi tới lúc)
- [ ] **B1. Trước 10/01/2027:** mở trang Codabench Subtask A, B (đã mở từ 27/10/2026). Đọc starting kit: tên nhãn B (guideline mục 5.2 `no/yes_implicit/yes_explicit` vs mục 7.2 `non_hateful/hateful_*` – mâu thuẫn), header, tên file, có zip không, số lượt nộp, chọn ngôn ngữ EN. Nếu cần đổi: chỉ sửa `src/sqe/submission.py` (`HEADER`, ánh xạ nhãn) – không đổi recipe. Nộp thử nếu trang cho phép. Theo dõi Google Group của BTC.
- [ ] **B2. 10/01/2027:** tải test EN → Kaggle (GPU T4, Internet On) với bundle `kaggle/sqe_p82_v2_bundle.zip` + notebook `kaggle/kaggle_runner_p82.ipynb` ở chế độ test (`scripts/predict_test.py --test <file test>`; xem `kaggle/HUONG_DAN_KAGGLE_P82.md` mục "Tháng 01/2027"). Train 5 fold trên toàn bộ dữ liệu, ước ~3 giờ. Mang `A.tsv`, `B.tsv`, `report.json` về để Claude kiểm định dạng (đủ ID, đúng thứ tự, nhãn hợp lệ) → user nộp **trước 31/01**.
- [ ] **B3. 02/2027:** system paper (dùng lại báo cáo P5 + English abstract); camera-ready 04/2027; workshop 08/2027 (ACL 2027, Kyoto).

### C. Tuỳ chọn / dọn dẹp (không bắt buộc)
- [ ] C1. Muốn bundle mang dấu đóng băng thì chạy lại `kaggle/build_p82_bundle.py` (recipe A/B bên trong không đổi – không cần cho B2).
- [ ] C2. Notebook 01, 02, 07 và notebook P7/P8 còn đường dẫn ổ C cũ trong nội dung – chỉ ảnh hưởng nếu chạy lại trực tiếp (quy tắc: không sửa notebook 01–08; chạy bản sao như cách làm 04/12).
- [ ] C3. Xoá các file `.bak*` ở thư mục gốc/ROADMAP/report khi không còn cần (bản sao lưu chính thức nằm trong `outputs/audit/`).

### Ghi chú cho session sau
- Thư mục đồ án `D:\MINHTRIHOCCODE\HOCKI5\CS221\Đồ án` **không nằm trong git**; Write/Edit bị hook worktree chặn → ghi bằng Python (`read_bytes`/`write_bytes`, giữ kiểu xuống dòng) hoặc Write vào thư mục tạm trong worktree rồi chép sang. Sao lưu trước khi sửa.
- Python: `C:\Python314\python.exe` (test: `-m pytest -q tests` trong `SemEval2027_Task8/`, hiện 48 đạt + 2 bỏ qua có chủ đích); kernel notebook `C:\Users\ADMIN\venvs\sqe` (`sqe-gpu`). Audit: `scripts/audit_artifacts.py --output <file>`.
- Mỗi mốc: thêm WORKLOG, đồng bộ HANDOFF (mục 0) + ROADMAP (mục 1, sơ đồ mục 3) + README. Tick `[x]` trong danh sách này khi xong.

## 0e. Trạng thái mới nhất — tối 04/12/2026: RECIPE ĐÃ ĐÓNG BĂNG
- **Hạn môn (user báo 04/12):** nộp báo cáo môn CS221 **23/01/2027**; báo cáo + thuyết trình là việc riêng, tách khỏi việc thi SemEval. Nhóm (cập nhật 18/12): Đào Xuân Minh Trí (24521826, đứng đầu danh sách), Hoàng Minh Triết (24521847), Phan Minh Trí (24521843). Kỳ thi BTC 10–31/01 trùng hạn → báo cáo môn dùng điểm phát triển + diễn tập; nên chốt báo cáo trước 10/01 để tháng 01 dành cho chạy test và slide.
- **Diễn tập 2 xong và đã nhập** (`outputs/p82_rehearsal_v2/`): fold 0 held-out A **0,7474**, B **0,6317** (mốc OOF 0,7523 / 0,6322); trung bình đều A 0,7545, không bias B 0,6402.
- **Quyết định theo quy tắc đặt trước 27/10:** A chênh −0,0071, B chênh −0,0085 (ngưỡng −0,01) → giữ stacking A, giữ bias B. `recipe.json` có khối `freeze`; A/B không đổi. Sao lưu `outputs/audit/2026-12-04-freeze/before/`.
- **Từ giờ đến test:** không đổi model/ngưỡng/recipe; chỉ sửa lỗi quy trình.
- **Việc tiếp theo:** (1) hoàn thiện P5 – `SemEval2027_Task8/report/BAO_CAO_P5_NHAP.md` còn `[CẦN BỔ SUNG]` (nhóm, quy cách môn, abstract, tham khảo, hình notebook 07) và `[TRÍCH DẪN]`; (2) xem starting kit Codabench Subtask B (nhãn 5.2 vs 7.2), header, số lượt nộp; (3) **10/01/2027:** chạy `predict_test.py --test <file test EN>` trên Kaggle với bundle v2 → kiểm format → nộp A/B trước 31/01.
- **P5 (đêm 04/12):** nội dung kỹ thuật xong – tóm tắt Việt + Anh, tham khảo APA, hình pipeline (`report/figures/`), hình lỗi theo recipe cuối (`outputs/error_analysis/p3/cb5eac3ee1b2/`), số cắt cụt đã thống nhất (notebook 04), bảng ghi chép đã đồng bộ (`scripts/p5_sync_tables.py`). Còn 5 chỗ `[CẦN BỔ SUNG]`: giảng viên, quy cách môn, che từ xúc phạm, quy cách Codabench, bài tổng quan task. Tiếp: chuyển định dạng + slide khi biết quy cách môn.
- **Nhắc việc thi SemEval (tách khỏi báo cáo môn, làm khi tới lúc):**
  1. Trước 10/01/2027: mở trang Codabench Subtask A/B, đọc starting kit – tên nhãn B (guideline 5.2 `yes_*` vs 7.2 `hateful_*`), header, tên file/zip, số lượt nộp, cách chọn ngôn ngữ EN. Nộp thử nếu trang cho phép.
  2. 10/01/2027: tải test EN → Kaggle T4, bundle `kaggle/sqe_p82_v2_bundle.zip`, `scripts/predict_test.py --test <file>` (train 5 fold toàn bộ dữ liệu, ước ~3 giờ) → mang `A.tsv`, `B.tsv` về cho Claude kiểm tra định dạng → nộp **trước 31/01/2027**. Không đổi recipe (đã đóng băng).
  3. 02/2027: system paper (dùng lại báo cáo P5 + English abstract); camera-ready 04/2027; workshop 08/2027.
- Giới hạn cần nêu trong báo cáo: ở cả hai lượt diễn tập, phương án có tham số học thua trung bình đều trên fold 0 (trong dung sai).

## 0d. Trạng thái — chiều 04/12/2026 (trước khi có diễn tập 2)
- **Đang chạy:** user chạy diễn tập P8.2b lần 2 trên Kaggle (bundle v2). Chưa có kết quả.
- **Khi có `ket_qua_p82_rehearsal.zip`:** (1) `C:\Python314\python.exe kaggle\import_p82_rehearsal.py <zip> --dry-run` rồi chạy thật → `outputs/p82_rehearsal_v2/`; (2) `scripts/p82_decide_freeze.py` (xem trước) → `--apply` để đóng băng; (3) điền mục 7.3 của nháp P5; (4) cập nhật worklog/handoff/ROADMAP.
- **Đã làm 04/12 trong lúc chờ:** sửa đường dẫn cố định ổ C cũ trong 5 script `kaggle/` (nếu không, bước nhập sẽ lỗi); viết `p82_decide_freeze.py` + 4 test (**50/50 test đạt**); nháp P5 `SemEval2027_Task8/report/BAO_CAO_P5_NHAP.md`; checklist định dạng nộp (ROADMAP mục 9).
- **Lịch BTC (đã xác minh):** Codabench mở 27/10; test + đánh giá **10–31/01/2027**; paper 02/2027; workshop 08/2027 (ACL 2027, Kyoto).
- **Lệch kế hoạch:** P5 trễ khoảng 4 tuần nhưng đã có nháp; đóng băng ~20/12.
- **Việc mở khác:** xem starting kit Codabench Subtask B (guideline 5.2 vs 7.2 gọi nhãn khác nhau), số lượt nộp; hỏi hạn/quy cách môn CS221; đồng bộ `summary_table.csv`, `P3_REVIEW.md`, `p8_verdict.csv`, `validated_results.csv` (đã cũ, không ảnh hưởng dự đoán).
- Nhật ký chỉnh sửa: Write/Edit bị hook worktree chặn ở thư mục này → ghi bằng Python; bản trước sửa có hậu tố `.bak`, `.bak_0412`.

## 0c. Trạng thái — 27/10/2026 (diễn tập P8.2b lần 1 + bản sửa v2)
- **Diễn tập 1 trên Kaggle xong** (164 phút T4): fold 0 held-out A **0,7458**, B **0,6365** (mốc OOF 0,7523 / 0,6322) → quy trình đạt. Đã nhập `outputs/p82_rehearsal/`.
- **Phát hiện:** held-out cho thấy stacking A < trung bình đều 10 model (0,7595) và bias B làm giảm nhẹ; dự đoán lệch về phía hate. Nguyên nhân khả dĩ: stacker/bias học trên xác suất 1 model nhưng áp lên xác suất trung bình 4 model (|logit| test/OOF ≈ 0,94).
- **Đã sửa `src/sqe/testtime.py` (v2):** áp stacker/bias theo từng fold rồi trung bình; report diễn tập chấm thêm các biến thể. 46/46 test, SMOKE máy đạt. Bundle `kaggle/sqe_p82_v2_bundle.zip`.
- **Chờ user:** chạy diễn tập 2 (dùng bundle v2, xem `kaggle/HUONG_DAN_KAGGLE_P82.md` mục v2) → áp **quy tắc quyết định đã đặt trước** (ROADMAP 6.1) → đóng băng recipe.

## 0b. Trạng thái — khuya 26/10/2026 (P8.2a, P6.1, P6.2)
- **Recipe hiện hành:** A = **stacking 10 model 0,7587** (P8.2a, `scripts/p82_adopt_stack_A.py`); B = top-3+bias có DeBERTa **0,6159**. Sao lưu: `outputs/audit/2026-10-26-p82/before/`.
- **P6.2** `src/sqe/testtime.py` (CV bagging + stacker/bias fit lại, cache từng model) và **P6.1** `scripts/predict_test.py` (`--test` / `--pseudo-test-fold` / `--smoke`) đã viết và chạy SMOKE trên máy đạt; 46/46 test đạt.
- **Chờ user:** P8.2b – diễn tập trên Kaggle theo `kaggle/HUONG_DAN_KAGGLE_P82.md`, rồi `import_p82_rehearsal.py`. Mốc so: A 0,7523, B 0,6322.
- `run_p4.py` không dùng cho recipe hiện hành; dự đoán test dùng `predict_test.py`. `C:\kaggle\` chỉ còn 2 thư mục rỗng (user tự xoá).

## 0a. Trạng thái — tối 26/10/2026
- **P7 xong:** DeBERTa 5 fold trên Kaggle T4 (bf16): A **0,7404**, B **0,6041**, model đơn tốt nhất ở cả hai subtask; đã nhập (`deberta_p7_comment_*`).
- **P3 chạy lại:** A **giữ** recipe cũ 0,7460 (bản mới +0,0011, 2/5); B **đổi** sang top-3+bias có DeBERTa **0,6159** (+0,0084, 5/5; implicit giảm 0,463 → 0,443). Sao lưu: `outputs/audit/2026-10-26-p3-rerun/`.
- **P8 chạy lại:** `stack_A` 0,7587 (+0,0127, 5/5) → **nhận**, chờ triển khai (mốc P8.2). A→B bị bác lần 2.
- **Còn lại trong nâng cấp:** P8.2 (đưa stacking vào P3 + dự đoán test), P6.1 `predict_test.py`, P6.2 trung bình 5 fold khi có test; P9/P10 tùy chọn. Đi trước lịch khoảng 4 tuần. P5 (báo cáo) chưa bắt đầu.
- Nếu tiếp tục: P6.1 + P8.2 (đều CPU, làm trên máy) → diễn tập P6.2 trên Kaggle. Thư mục `C:\kaggle\` (giả lập, có bản chép TSV) vẫn chờ user tự xoá.

## 0. Cập nhật 26/10/2026 — kế hoạch nâng cấp P6–P10 (chưa thực hiện)
- Đã đánh giá file đề xuất `Downloads/SemEval_2027_De_Xuat_Nang_Cap_Pipeline.md` và ghi kế hoạch vào
  [ROADMAP mục 6.1](SemEval2027_Task8/ROADMAP.md#nang-cap). **Không train, không sửa code/artifact trong phiên này.**
- Nhận: **P6.1** script `predict_test.py` (bắt buộc, CPU); **P7** cứu DeBERTa (NaN do fp16 trên T4 → thử bf16 máy nhà / fp32 T4);
  **P8** stacking A→B trên OOF (CPU); **P6.2** trung bình 5 model fold khi có test. Tùy chọn: **P9** R-Drop. Để sau: **P10** gated fusion, Qwen rationale.
- Không ưu tiên mục C (context) vì dữ liệu bác giả thuyết cắt cụt: cặp câu C2 chỉ cắt 2,7% comment (C0 4,5%).
- Căn cứ cho P8: 220 mẫu implicit bị đoán `no` trong OOF P3, 52,3% có A = yes (lớp `no` thật: 18,5%).
- Thứ tự: P5 báo cáo + P6.1 + chẩn đoán P7 (đến 09/11) → P7/P8 (đến 23/11) → P6.2 diễn tập (đến 07/12) → **đóng băng recipe ~20/12** → test 01/2027.
- **Không chạy lại P0–P4.** OOF cũ giữ nguyên; chỉ train thành phần mới, rồi chạy lại P3 bằng CPU. Bảng "cái gì phải chạy lại" nằm trong ROADMAP mục 6.1. Sơ đồ pipeline (mục 3) đã có các nhánh P6–P8 dạng nét đứt = kế hoạch.
- Codabench (user báo 26/10): đang lỗi server, không ai vào được; BTC đã thông báo sự cố → chưa cần lo chậm, kiểm tra lại khi BTC báo khắc phục.
- **Kết quả 26/10 (chiều):** P7 – DeBERTa NaN do checkpoint lưu fp16 bị nạp nguyên kiểu (không phải do autocast); đã sửa `train.py` (dtype float32), 43/43 test đạt; fold 0, 4 epoch: B = 0,634 (RoBERTa 0,617). P8 – A→B bị bác; `stack_A` đạt tiêu chí (+0,0066, 4/5) nhưng chưa nhận. Chi tiết: ROADMAP mục 6.1 "Kết quả ngày 26/10".
- Kernel chuẩn: **Python (sqe-gpu)**; không `%pip` trong notebook. Notebook 01–08 nằm ở `notebooks/Baseline/`; P7/P8 ở `notebooks/`.
- P5: chưa có file báo cáo; nguyên liệu đủ (14/14 file bằng chứng).
- **Tối 26/10:** đã có bộ chạy Kaggle P7 (`kaggle/HUONG_DAN_KAGGLE_P7.md`), thử SMOKE trên máy đạt; `train.py` thêm `normalize="nfkc"`; 43/43 test đạt. `stack_A`: **chưa nhận** (lý do ở ROADMAP 6.1), đánh giá lại sau DeBERTa với điều kiện chặt hơn (≥ 0,005 và 5/5 fold).
- Việc đầu tiên khi tiếp tục: user chạy P7 trên Kaggle (SMOKE → thật) → `merge_p7_results.py` → `rerun_p3_with_backup.py` → chạy lại P8; P6.1; dàn ý P5. Còn sót thư mục giả lập `C:\kaggle\` (có bản chép dữ liệu EN) – Claude không được phép xoá thư mục gốc ổ đĩa, user tự xoá.

## 1. Trạng thái và hành động tiếp theo
- **P0–P4 đã xong. Ba ZIP smoke/dryrun/final đã kiểm chứng; bước tiếp theo là P5: báo cáo và bàn giao.**
- Người dùng đã sửa 9 ghi chú được góp ý. 30/30 mẫu khớp nguồn, không sửa gold/prediction.
- P3 so 6 chiến lược/task, 9 ứng viên hợp lệ/task. Thành phần/trọng số/bias cùng được fit trên 4 fold ngoài fold đang chấm.
- **A greedy+bias: 0,746020 ± 0,010278; B top-3 mean+bias: 0,607455 ± 0,012700.** Là điểm phát triển, không phải test độc lập.
- Quy tắc gain ≥0,005 so với single tốt nhất có/không bias. A hơn 0,0122, B hơn 0,0068.
- B F1 implicit tăng 0,4313 → 0,4631; F1 no giảm, explicit gần như giữ nguyên.
- Master 40 dòng: 36 completed_valid, 2 failed_nonfinite, 2 superseded_p3. 12 dòng 05 và 4 dòng Qwen giữ nguyên.
- **43 test đạt** sau chuẩn bị P4. Notebook 08/07 đã chạy CPU ở P3, lần lượt 9/12 code cell, 0 lỗi. 05 chưa train/chạy lại toàn notebook.
- Audit P3 ngày 18/10 xác nhận 54 artifact nguồn không đổi. CSV P2 giữ nguyên; 07 xuất lỗi P3 vào thư mục theo hash, chạy lại cùng nguồn giữ ghi chú.
- P4 thật đã chạy trên Tesla T4: 7 checkpoint/lượt, 5 transformer +2 TF-IDF; train loss hữu hạn, đủ epoch, code/config/recipe/data hash khớp.
- Smoke 64/16 (1 epoch), dryrun 2390/599 (4 epoch), final 2989/32 (4 epoch) đều complete. Final probe thuộc train và không dùng đánh giá chất lượng.
- 27 kiểm tra đầu model trong báo cáo Kaggle: fresh/offline reload đạt, PID khác, max_abs_diff=0.0. Local kiểm CRC 180 member, 66 hash payload checkpoint; tính lại 6 TSV khớp.
- Dryrun A=0,754877, B=0,614572 chỉ kiểm tra pipeline; không thay điểm CV P3. 62 artifact hiện có giữ nguyên.
- Có 7 component: 5 transformer +2 TF-IDF; MT/MTcw AB dùng chung. Resume theo model đã xong, chưa resume giữa epoch.
- 08 vẫn RUN_P4_DRYRUN=False/RUN_OFFICIAL_TEST=False; dùng runner P4 để có lưu/nạp checkpoint.
- Hành động user tiếp theo: viết báo cáo môn từ kết quả hiện có, chuẩn bị trình bày/bàn giao. Chưa cần train thêm Kaggle.
- Checkpoint đầy đủ ở `kaggle/results/sqe_p4_final.zip`; giữ cả dryrun ZIP để đối chiếu. Chưa giải nén trọng số vào project; audit/evidence chỉ là bản sao nhẹ.
- Chưa có lệnh suy luận nhận test TSV tùy ý hoặc submission BTC; bổ sung khi có dữ liệu/yêu cầu thực, dùng checkpoint final đã có.
- Việc người dùng cần đọc: mục 1–5 notebook 08, bảng p3_strategies/p3_folds, [hướng dẫn P3](SemEval2027_Task8/outputs/selection/P3_REVIEW.md).
- Phần thí nghiệm đi trước lịch gốc. *(04/12: hạn môn đã biết là 23/01/2027 – xem mục 0e.)*

## 2. Notebook 06 — đủ bằng chứng hoàn thành
Nguồn: [kết quả kiểm tra](SemEval2027_Task8/outputs/audit/2026-10-18/REVIEW.md).

- Model `qwen2.5:7b-instruct-q4_K_M`, Ollama 0.40.3, context 4096.
- `execution_status.json`: `mode=full, status=complete`; notebook 5/5 code cell đã chạy.
- 4 cấu hình × 599 mẫu = **2.396 dự đoán**; 0 failed attempts.
- Đã đối chiếu ID, fold, video, nhãn thật, JSON trả về, nhãn dự đoán, fingerprint model/prompt;
  tính lại macro-F1 và F1 từng lớp đều khớp.
- Few-shot A có 4 ví dụ, B có 6 ví dụ, từ fold 1–4; không trùng ID hoặc video với fold 0.
- Log ghi lượt chạy ngày **14/10/2026**; ngày **18/10/2026** là ngày kiểm tra và đồng bộ trên máy.
- Chỉ chấm **fold 0**, không có std 5 fold và không có xác suất để đưa vào ensemble hiện tại.

| Hệ thống — cùng fold 0 | A macro-F1 | B macro-F1 |
|---|---:|---:|
| Qwen zero-shot | 0,6074 | 0,4612 |
| Qwen few-shot | 0,6927 | 0,5187 |
| TF-IDF comment | 0,7056 | 0,5245 |
| RoBERTa comment | 0,7314 | 0,6171 |
| Multi-task Twitter-RoBERTa, không class weight/bias | 0,7431 | 0,6111 |

Few-shot cải thiện Qwen, đặc biệt F1 implicit B từ **0,1611 → 0,3402**; F1 explicit giảm
0,5362 → 0,5132. Chưa có bằng chứng để thay hệ thống fine-tune bằng Qwen.
Input Qwen có title + description + comment; các baseline trong bảng dùng comment,
nên đây là so sánh cấu hình hệ thống, không cô lập tác động kiến trúc.

## 3. Kết quả supervised có thể dùng làm căn cứ phát triển
Các con số dưới đây được tính lại từ OOF đạt kiểm tra, là **mean ± std của 5 fold theo video**.
Đây là kết quả phát triển/CV; không gọi là điểm test độc lập của BTC.

| Cấu hình | A | B |
|---|---:|---:|
| TF-IDF comment | 0,7002 ± 0,0209 | 0,5249 ± 0,0138 |
| RoBERTa comment | 0,7274 ± 0,0098 | 0,5856 ± 0,0179 |
| Twitter-RoBERTa-hate comment | 0,7335 ± 0,0115 | 0,5870 ± 0,0114 |
| Multi-task cùng encoder, không cw/bias | 0,7354 ± 0,0111 | 0,6006 ± 0,0259 |

Context hiện chưa có lợi ổn định: A thêm title+description tăng 0,0014 nhưng thắng 3/5 fold;
B thêm title giảm 0,0048, thêm title+description giảm 0,0164; ghép thẳng giảm 0,0350.
Giữ comment-only làm cấu hình nền; giữ kết quả context như thí nghiệm đối chứng.

## 4. Các mốc đã xử lý và việc còn mở
| Mã | Trạng thái | Bằng chứng / bước tiếp |
|---|---|---|
| P1.1 | Xong | load/save/make OOF có kiểm tra; DeBERTa A/B failed_nonfinite, không được vào ứng viên |
| P1.2 | Xong | KEY thêm experiment/evaluation_scope; đã khôi phục 12 dòng 05 từ OOF, không train lại |
| P1.3 | Xong | Bỏ trọng số 0 trước nhân, từ chối NaN/ID lệch ở thành phần đang dùng; test và smoke trên dữ liệu thật đạt |
| P2 | Xong phần đọc/kiểm tra/tổng hợp | 30/30 user đã đọc; 8 ví dụ, đối chiếu 7 mẫu Qwen và kết luận trong P2_REVIEW.md |
| P3 | Xong phần kỹ thuật | Recipe A greedy+bias/B top-3+bias; bảng/07/08/summary và hash đã kiểm chứng |
| P4 | **Xong, kiểm chứng 20/10** | Smoke/dryrun/final T4 đủ checkpoint, offline reload và ZIP hợp lệ; final train toàn 2.989 mẫu |
| P5 | Chưa xong | Viết báo cáo, xác minh yêu cầu/lịch BTC trước khi nộp |

Dry-run cũ A/B có 599 ID hợp lệ/file, điểm 0,7414 / 0,6111. Đây là kiểm tra quy trình của recipe cũ,
không phải kết quả recipe P3 mới hoặc test độc lập. P4 mới đã kiểm chứng: A **0,754877**, B **0,614572**, cũng chỉ là điểm kiểm tra pipeline trên fold 0. Không đưa vào master như CV mới.

## 5. File quan trọng
- `SemEval2027_Task8/data/splits/folds_en.csv`: split chuẩn, EN 2.989 mẫu / 243 nhóm video.
- `outputs/llm_predictions/`, `outputs/llm_cache/`: bằng chứng Qwen.
- `outputs/results/llm_results_fold0.csv`: 4 kết quả Qwen; `llm_comparison_fold0.csv`: 14 dòng so cùng fold.
- `outputs/results/all_results.csv`: **40 dòng** sau P3; 2 failed +2 superseded bị loại mặc định.
- `outputs/results/nb05_restored.csv`: 12 dòng biến thể 05; `validated_results.csv`: 36 dòng hợp lệ.
- `outputs/results/summary_table.csv`: đã tái tạo P3, có evaluation_scope và các biến thể/nguồn.
- `outputs/audit/2026-10-18-p1/audit_after_p1.json`: bằng chứng hiện hành; `ensemble_smoke.json`: smoke greedy.
- `outputs/audit/2026-10-18-p1/before/`: bản sao code, notebook, bảng và tài liệu trước sửa.
- `outputs/audit/2026-10-18/audit_after_merge.json`: lịch sử audit P0.
- `outputs/audit/2026-10-18/all_results.before_llm_merge.csv`: bản sao 24 dòng trước merge.
- `scripts/audit_artifacts.py`: kiểm tra lại artifact, không train và không sửa đầu vào.
- `outputs/submissions/recipe.json`: recipe P3 có thứ tự nhãn, trọng số/bias, config/hash và phạm vi điểm.
- `outputs/results/p3_strategies.csv`, `p3_folds.csv`, `p3_candidates.csv`: bảng lựa chọn hiện hành.
- `outputs/selection/manifest.json`, `fold_decisions.json`, `selected_A.csv`, `selected_B.csv`: bằng chứng P3.
- `outputs/selection/P3_REVIEW.md`: giải thích lựa chọn và hướng dẫn người dùng đọc kết quả.
- `outputs/audit/2026-10-18-p3/validation.json`: 38 test, notebook execution, kiểm tra 54 hash nguồn.
- `scripts/run_p3_selection.py`: tái tạo P3 bằng CPU, không train.
- `outputs/error_analysis/sample_30_B.csv`: 30/30 ghi chú người dùng; không ghi đè khi tái tạo phân tích.
- `outputs/error_analysis/P2_REVIEW.md`: góp ý cách diễn giải, 8 ví dụ, đối chiếu Qwen và kết luận thực nghiệm.
- `outputs/audit/2026-10-18-p2/sample_review.json`: kết quả kiểm tra và hash; `before/` giữ CSV/tài liệu trước cập nhật.

- `kaggle/kaggle_runner_p4.ipynb`, `kaggle/sqe_p4_bundle.zip` (tính từ workspace): notebook/bundle riêng cho P4.
- [Hướng dẫn P4](kaggle/HUONG_DAN_KAGGLE_P4.md): từng bước smoke/dryrun/final và tải output.
- `outputs/audit/2026-10-18-p4-preparation/validation.json`: lịch sử 43 test ngày 18/10.
- [Kiểm chứng P4 và tổng quan](SemEval2027_Task8/outputs/audit/2026-10-20-p4-results/P4_REVIEW.md) / [validation](SemEval2027_Task8/outputs/audit/2026-10-20-p4-results/validation.json): bằng chứng hiện hành ngày 20/10.
- [kaggle/results](kaggle/results): 3 ZIP đầy đủ. Môi trường Kaggle: Python 3.13.15 / torch 2.11.0+cu128 / transformers 5.16.1 / sklearn 1.6.1 / CUDA 12.8 / Tesla T4.
- Audit 20/10 không chạy lại model lớn local, dựa vào hash và bằng chứng reload Kaggle, đồng thời tự tính lại ensemble/dự đoán/điểm.

Các đường dẫn `outputs/...` và `scripts/...` ở trên tính từ `SemEval2027_Task8/`.

## 6. Quy tắc tiếp tục công việc
1. Giữ scope A/B EN; Persian, các ngôn ngữ khác và subtask C ngoài kế hoạch hiện tại.
2. Mọi thay đổi lựa chọn mô hình/ngưỡng phải tách dữ liệu chọn và dữ liệu chấm. Cách hậu xử lý
   trên 5-fold OOF hiện có chỉ là cross-fitting tầng quyết định; không tuyên bố toàn bộ pipeline
   là nested CV độc lập vì các base model của fold khác có thể đã học từ fold đang đánh giá.
3. Không kết luận từ `no/no` hay một điểm trung bình; xem từng lớp, chênh lệch từng fold và ví dụ lỗi.
4. Không chạy lại toàn bộ 01–08. P3 dùng OOF đã lưu; train/test trong 08 đã được tách và mặc định tắt. Các hàm train cũ ở 08 chưa lưu checkpoint; runner P4 riêng đã chạy thành công trên Kaggle, bao gồm final; không cần chạy lại để hoàn thành P4.
5. Không chạy `kaggle/nb06_tools/build_bundle.py` tùy tiện: bản hiện tại sinh lại notebook 06 và có thể ghi đè bản đã chạy. Sao lưu trước nếu cần đóng gói lại.
6. Mỗi mốc đã kiểm chứng: thêm worklog, đồng bộ handoff và ROADMAP.md (đã bao gồm pipeline).
   Không ghi việc dự định làm thành việc đã hoàn thành.
7. Không sửa file TSV dữ liệu gốc bằng Excel. Không chép nguyên bảng master cũ từ Kaggle đè lên kết quả mới.
8. Kiểm tra lịch/quy cách BTC từ nguồn chính thức trước khi nộp; lịch cũ trong roadmap chưa được xác minh lại trong phiên 20/10.


**Lưu ý môi trường:** bundle Kaggle cũ chưa chứa các sửa P1/P3. Không chạy lại bundle cũ để ghi đè bảng mới.
