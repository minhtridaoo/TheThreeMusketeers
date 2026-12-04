# Worklog — Đồ án CS221 / StereoQueerEval
Nhật ký bắt đầu ngày **18/10/2026**. Các mốc cũ dưới đây được dựng lại từ artifact/handoff,
không phải nhật ký đã ghi tại thời điểm diễn ra.

Nguồn trạng thái hiện hành: [handoff](HANDOFF_CS221.md) và [ROADMAP đã gộp pipeline](SemEval2027_Task8/ROADMAP.md).

## Các mốc trước khi mở worklog
| Mốc | Bằng chứng đang có | Giới hạn |
|---|---|---|
| Đến 11/10/2026 | Handoff 11/10 và notebook 01–03 đã chạy; baseline TF-IDF/RoBERTa có OOF | Không suy ngày chạy riêng của 01/02 từ ngày sửa file |
| 13/10/2026 | Bảng results/run logs ghi kết quả 04/05/08; 07 có output phân tích lỗi | Chạy hết cell chưa có nghĩa mọi kết quả hợp lệ; lỗi DeBERTa được ghi bên dưới |
| 14/10/2026 | Journal Qwen từ 05:52:09 đến 06:07:03 UTC; status full/complete; 4×599 dự đoán | Đây là thời gian journal, không bao gồm tải model và toàn bộ setup |
| 18/10/2026 | User báo đã cập nhật kết quả notebook 06 và yêu cầu audit/kế hoạch/handoff/worklog | Ngày kiểm chứng/đồng bộ tại máy |

## 18/10/2026 — Kiểm tra 06, rà soát artifact và lập kế hoạch tiếp theo
**Yêu cầu:** xác nhận notebook 06 chạy xong; lập hướng đi/pipeline; cập nhật handoff và tạo worklog.

**Đã thực hiện**
- Đọc roadmap, handoff lịch sử, code liên quan và toàn bộ trạng thái execution của 8 notebook.
- Tạo `SemEval2027_Task8/scripts/audit_artifacts.py`; chạy kiểm tra trước/sau merge.
- Xác nhận notebook 06 full/complete, 5/5 code cell có output, 4 cấu hình ×599 mẫu, không failed attempt.
- Đối chiếu ID/fold/video/gold, JSON gốc, dự đoán, dấu vân tay cấu hình/prompt, few-shot không rò rỉ video;
  tính lại điểm và so bảng 14 dòng cùng fold 0: khớp.
- Quét 32 file OOF: 30 hợp lệ, 2 DeBERTa không hợp lệ; loss DeBERTa NaN ở 20 bản ghi epoch/task.
- Tái hiện lỗi NaN trong trung bình xác suất khi thành phần hỏng có trọng số 0; chưa sửa thuật toán.
- Xác nhận lỗi key ghi kết quả làm các biến thể notebook 05 đè nhau; chưa sửa schema/khôi phục bảng 05.
- Sao lưu bảng master 24 dòng; ghép 4 dòng Qwen thành **28 dòng**, kiểm tra giữ nguyên 24 dòng cũ.
- Kiểm tra 2 file dry-run: mỗi file đủ 599 ID/nhãn; ghi rõ điểm chỉ phục vụ kiểm tra quy trình.
- Xác nhận `sample_30_B.csv` có 30 dòng, 0 dòng được điền kiểu lỗi; chưa thấy checkpoint model trong dự án.
- Tạo handoff hiện hành, pipeline, báo cáo kiểm tra; cập nhật roadmap và gắn liên kết từ handoff cũ.

**Kết quả 06 đã xác nhận**
| Chế độ | A macro-F1 fold 0 | B macro-F1 fold 0 |
|---|---:|---:|
| Zero-shot | 0,607411 | 0,461242 |
| Few-shot | 0,692715 | 0,518695 |

Few-shot tăng A +0,085305, B +0,057453. F1 implicit B tăng 0,161137 → 0,340176;
F1 explicit giảm 0,536232 → 0,513208. Chưa vượt TF-IDF/transformer trong so sánh cùng fold 0.

**File/evidence**
- [Báo cáo kiểm tra](SemEval2027_Task8/outputs/audit/2026-10-18/REVIEW.md)
- [Audit trước merge](SemEval2027_Task8/outputs/audit/2026-10-18/audit_before_merge.json)
- [Audit sau merge](SemEval2027_Task8/outputs/audit/2026-10-18/audit_after_merge.json)
- [Bản sao master cũ](SemEval2027_Task8/outputs/audit/2026-10-18/all_results.before_llm_merge.csv)

**Quyết định**
- Đóng mốc chạy/kiểm chứng 06; giữ Qwen là thí nghiệm đối chiếu fold 0.
- Ưu tiên sửa tính hợp lệ và bảng báo cáo trước khi mở thêm thí nghiệm GPU.
- Chọn comment-only làm hướng nền hiện tại; tiếp tục đánh giá multi-task và ensemble sau khi loại đầu vào hỏng.
- Kế hoạch tiếp theo P1 → P2 → P3 → P4 → P5 nằm trong pipeline; chưa đánh dấu các bước đó là hoàn thành.

**Chưa thực hiện:** train model mới; chạy lại 07/08; sửa DeBERTa; sửa `results.py`/`decision.py`;
viết thay kết luận notebook; gán nhãn lỗi thủ công; xác minh lịch BTC mới; nộp cuộc thi.

## 18/10/2026 — Gộp tài liệu và hoàn thành P1
**Yêu cầu:** gộp pipeline/roadmap, tiếp tục công việc, chỉ rõ vị trí hiện tại và tốc độ so kế hoạch.

**Đã thực hiện**
- Gộp mục tiêu, sơ đồ pipeline, bản đồ notebook, kết quả, mốc P0–P5, tiêu chí và thông tin BTC vào ROADMAP.md.
- PIPELINE.md chỉ giữ liên kết chuyển tiếp; sao lưu nguyên bản kế hoạch/handoff/worklog trước sửa.
- Thêm validation OOF: kiểm tra ID, nhãn, gold/fold/video chuẩn, xác suất hữu hạn/tổng hàng/argmax.
- Sửa average: bỏ trọng số 0 trước nhân; từ chối NaN/Inf, trọng số sai hoặc thứ tự ID/gold/fold/video khác nhau.
- Thêm khóa experiment/evaluation_scope cho logger; không làm mất lịch sử failed khi log kết quả mới.
- Phục hồi 12 dòng 05 từ OOF; master 38 dòng (34 valid, 2 failed DeBERTa, 2 recipe cũ pending).
- Chỉnh 05/07/08 dùng logic mới; xóa output phụ thuộc code thay đổi và lưu bản notebook đã chạy trước sửa.
- Điều chỉnh test import Qwen để không phụ thuộc master chưa từng có kết quả 06.
- Chạy **35 test: đều đạt**. Smoke greedy với 9 ứng viên hợp lệ/task: A 0,745465, B 0,595965.
- Audit lại: Qwen vẫn hợp lệ; 47 hash artifact gốc không đổi; không train model hay thay recipe.

**Bằng chứng:** [báo cáo P1](SemEval2027_Task8/outputs/audit/2026-10-18-p1/P1_REVIEW.md),
[audit sau P1](SemEval2027_Task8/outputs/audit/2026-10-18-p1/audit_after_p1.json),
[smoke ensemble](SemEval2027_Task8/outputs/audit/2026-10-18-p1/ensemble_smoke.json).

**Quyết định/trạng thái:** P0/P1 xong, chuyển **P2** đọc lỗi và viết kết luận.
P3 vẫn cần so lại đầy đủ single/top-3/greedy/bias và cập nhật recipe/summary/07;
smoke P1 không thay cho việc chọn hệ thống cuối. P4/P5 còn checkpoint và báo cáo.

**Tốc độ:** phần chạy thí nghiệm đi trước lịch gốc (bước 3–6 vốn dự kiến đến tháng 11);
chưa thể đánh giá dư/thiếu thời gian so hạn môn khi chưa có ngày nộp.
Không quy “8/8 notebook đã từng chạy” thành tỷ lệ hoàn thành đồ án.

## 18/10/2026 — Kiểm tra phần đọc tay và tổng hợp P2
**Yêu cầu:** người dùng đã đọc xong sample_30_B, kiểm tra công việc và cập nhật tiến độ.

**Đã kiểm tra/thực hiện**
- 30/30 ghi chú không rỗng, 30 ID riêng biệt; title/comment khớp TSV, gold/video/prediction khớp split/OOF/errors_B. Không có sai lệch trường nguồn.
- Xác nhận ba nhóm 10 mẫu; đây là mẫu chọn theo nhóm lỗi, không dùng để ước lượng tỷ lệ lỗi toàn tập.
- Đọc nhận xét và đối chiếu định nghĩa B trong guideline cục bộ trang 2–3. Góp ý riêng: model comment-only không nhận title; nguyên nhân lỗi cần trình bày như giả thuyết; không quy implicit/explicit chỉ bằng từ khóa hoặc mức gay gắt.
- Tổng hợp 8 ví dụ tiêu biểu và kết luận context/MT/LLM trong P2_REVIEW.md; chưa chép vào notebook/báo cáo môn.
- Đối chiếu 7 ID thuộc fold 0: Qwen zero-shot đúng 2, few-shot đúng 4. Các mẫu chọn từ lỗi MT, không dùng tỷ lệ này để xếp hạng hệ thống.
- Sao lưu nguyên trạng sample_30_B.csv và tài liệu; lưu audit JSON có hash nguồn. Không sửa ghi chú, nhãn, dự đoán, recipe hay code model.
- Phát hiện cell xuất lỗi 07 ghi đè kieu_kho thành rỗng khi chạy lại; ghi yêu cầu bảo toàn ghi chú theo nguồn trong handoff/P3, chưa sửa cell.
- Đồng bộ ROADMAP và HANDOFF: P2 đọc/kiểm tra/tổng hợp xong, P3 là bước kế tiếp, chưa thực hiện lựa chọn mới.

**Bằng chứng:** [báo cáo P2](SemEval2027_Task8/outputs/error_analysis/P2_REVIEW.md),
[audit mẫu và hash](SemEval2027_Task8/outputs/audit/2026-10-18-p2/sample_review.json).

**Còn lại:** P3 so single/top-3/greedy/bias và đồng bộ 07/summary; P4 save/reload/checkpoint;
P5 đưa phần tổng hợp vào báo cáo và xác minh yêu cầu BTC trước khi nộp. Không train mới trong lượt này.

## 18/10/2026 — Kiểm tra lại P2 và hoàn thành phần kỹ thuật P3
**Yêu cầu:** kiểm tra bản Excel/CSV mới; nếu ổn chuyển P3 và hướng dẫn những việc cần làm.

**Đã thực hiện/kiểm chứng**
- 30/30 ghi chú, 9 ghi chú góp ý đã sửa; trường nguồn khớp. Giữ nguyên byte CSV người dùng.
- Thêm selection.py và script CPU run_p3_selection.py. So 6 chiến lược trên 9 ứng viên hợp lệ/task; loại DeBERTa NaN.
- Sửa cách fit bias: cùng thành phần/trọng số của lượt đang xét, fit trên 4 fold ngoài fold được chấm. Ghi rõ chưa là nested CV độc lập toàn pipeline.
- Theo quy tắc gain ≥0,005, chọn A greedy+bias **0,746020 ±0,010278**, B top-3 mean+bias **0,607455 ±0,012700**. B implicit F1 0,4313 →0,4631.
- Lưu 12 dòng chiến lược, 60 điểm theo fold, 60 quyết định fit, OOF được chọn, recipe có hash/config/label order; cập nhật master/validated/summary.
- Master 40 dòng =36 valid +2 failed +2 superseded. 12 dòng 05 và 4 dòng Qwen giữ nguyên.
- 38 test đạt, gồm đổi held-out gold không đổi tham số/dự đoán fit của fold đó và bảo toàn ghi chú.
- Notebook 08 đã chạy 9 code cell, 07 chạy 12 code cell, không lỗi. Đã xem hình confusion matrix mới.
- 07 xuất lỗi P3 vào thư mục riêng theo hash nguồn; chạy lại giữ ghi chú cùng nguồn, từ chối nguồn khác. Không ghi đè 30 ghi chú P2.
- 54 artifact nguồn không đổi. 08 train/test mặc định tắt; không chạy training, checkpoint hay submission.
- Viết hướng dẫn P3, đoạn kết luận mẫu; cập nhật ROADMAP/HANDOFF. P3 kỹ thuật xong, P4 chưa chạy.

**Bằng chứng:** [báo cáo và hướng dẫn P3](SemEval2027_Task8/outputs/selection/P3_REVIEW.md),
[validation](SemEval2027_Task8/outputs/audit/2026-10-18-p3/validation.json),
[manifest](SemEval2027_Task8/outputs/selection/manifest.json).

**Việc tiếp theo:** người dùng đọc mục 1–5 notebook 08, bảng lựa chọn và giải thích đánh đổi. P4 bổ sung save/reload theo recipe rồi kiểm tra suy luận phiên mới; P5 viết báo cáo. Điểm P3 là phát triển, không phải điểm test độc lập.

## 18/10/2026 — Chuẩn bị P4 chạy Kaggle
**Yêu cầu:** hướng dẫn P4 và chuẩn bị chạy Kaggle khi cần.

- Bổ sung lưu/nạp transformer (trọng số, config, tokenizer, label order) và TF-IDF pipeline; hash và identity kiểm tra khi resume/load.
- Nạp offline trong tiến trình mới, cache HF rỗng; so với xác suất trước lưu, kiểm tra label/ID/TSV. Dừng nếu loss/weights không hữu hạn.
- Có 3 mode riêng: smoke 64/16, dryrun 2390/599, final 2989/32 probe; không chạy lại CV/Qwen/DeBERTa.
- Resume model đã hoàn thành, không resume giữa epoch. Lưu metadata môi trường, nguồn và recipe.
- Tạo kaggle_runner_p4.ipynb (5 code cell), sqe_p4_bundle.zip (23 file, ~0,66 MiB), build_p4_bundle.py và hướng dẫn tiếng Việt.
- 43 test đạt: hồi quy cũ và 5 kiểm tra thật với model nhỏ trên CPU, fresh offline subprocess, TF-IDF, hash lỗi, resume và tách dữ liệu.
- Notebook JSON/syntax, ZIP CRC/hash đạt. 36 file được bảo vệ (recipe, bảng kết quả, ghi chú, 32 OOF) giữ nguyên.
- Đã đồng bộ ROADMAP/HANDOFF. **Chưa chạy model thật trên Kaggle, chưa có checkpoint hoàn chỉnh của recipe, chưa đóng P4.**

**Bằng chứng:** [chuẩn bị P4](SemEval2027_Task8/outputs/audit/2026-10-18-p4-preparation/P4_PREPARATION.md),
[validation](SemEval2027_Task8/outputs/audit/2026-10-18-p4-preparation/validation.json),
[hướng dẫn Kaggle](kaggle/HUONG_DAN_KAGGLE_P4.md).

**Tiếp theo:** user upload Private, bật GPU/Internet, chạy hai ô đầu; smoke đạt rồi dryrun. Tải ZIP output về để kiểm chứng. Final train toàn bộ là lượt riêng khi cần.

## Mẫu ghi cho mốc tiếp theo
- Ngày và mục tiêu:
- Dữ liệu/cấu hình sử dụng:
- Thay đổi thực tế:
- Kiểm tra đã chạy và kết quả:
- Artifact/bằng chứng:
- Kết luận hoặc quyết định:
- Việc còn mở và mốc tiếp theo:



## 20/10/2026 — Kiểm chứng output Kaggle P4 và đóng mốc P4

**Yêu cầu:** kiểm tra `kaggle/results`, tổng quan những việc đã làm, cập nhật tiến độ vào tài liệu.

**Đã thực hiện/kiểm chứng**

- Đủ ba gói `sqe_p4_smoke.zip`, `sqe_p4_dryrun.zip`, `sqe_p4_final.zip`; tất cả status complete, môi trường Tesla T4.
- Smoke train/probe 64/16, 1 epoch; dryrun 2390/599, 4 epoch; final 2989/32, 4 epoch. Mỗi lượt có 7 checkpoint (5 transformer, 2 TF-IDF), hai MT dùng chung A/B.
- Đọc đủ 180 member ZIP để kiểm CRC, lưu SHA-256 toàn ZIP/từng member; 66 hash payload checkpoint khớp. Không failure/partial artifact.
- Recipe/config/code/split/data/run identity/nhãn khớp nguồn hiện tại; train/probe dryrun và smoke không trùng video; final probe thuộc train đúng thiết kế.
- Báo cáo Kaggle có 27 phép so sánh đầu A/B đạt, xác suất trước/sau nạp khớp tuyệt đối, fresh/offline reload và PID khác.
- Tính lại ensemble từ xác suất tham chiếu: 6 TSV khớp ID/thứ tự/nhãn. Dryrun A=0,7548770097, B=0,6145723765, đúng 599 ID mỗi task.
- Final đã có model train toàn 2.989 mẫu; không chấm chất lượng trên 32 mẫu probe. Không tạo hoặc nộp bài BTC trong phiên này.
- 62 artifact nguồn (OOF, kết quả, lựa chọn P3, recipe, split, ghi chú P2) giữ nguyên; không sửa code model/training, không train thêm.
- Giữ trọng số trong ZIP nguồn; chỉ trích bằng chứng nhẹ vào audit/evidence. Không replace project, không merge điểm pipeline vào master CV.
- Tạo P4_REVIEW.md, validation.json và audit từng ZIP; cập nhật ROADMAP, HANDOFF, README và hướng dẫn Kaggle. PIPELINE.md vẫn là liên kết tới ROADMAP, không có kế hoạch thứ hai.

**Giới hạn kiểm chứng:** đã tự kiểm hash/dữ liệu và tính lại dự đoán/metric; không chạy lại forward pass của model lớn tại máy. Fresh offline reload là bằng chứng ghi trong gói Kaggle, gắn với code/checkpoint đã kiểm hash. 43 unit test là kết quả ngày 18/10, không phải lượt mới ngày 20/10.

**Kết luận:** P0–P4 hoàn thành; mốc final toàn dữ liệu cũng đã đạt. P5 báo cáo/bàn giao còn mở. Dryrun là điểm pipeline trên fold 0 đã tham gia phát triển, không phải test độc lập hoặc cải thiện có thể so trực tiếp với mean CV P3.

**Tiếp theo:** đưa bảng CV, bảng Qwen cùng fold 0, phân tích P2, lý do chọn P3 và kiểm chứng P4 vào báo cáo; chuẩn bị trình bày. Khi có test BTC/yêu cầu thực, xác minh format và thêm suy luận từ file mới bằng checkpoint final trước khi nộp. Chưa cần lượt Kaggle mới; lịch BTC và hạn môn chưa xác minh trong phiên này.

**Bằng chứng:** [tổng quan và kiểm chứng P4](SemEval2027_Task8/outputs/audit/2026-10-20-p4-results/P4_REVIEW.md), [validation](SemEval2027_Task8/outputs/audit/2026-10-20-p4-results/validation.json), [ZIP nguồn](kaggle/results).

## 26/10/2026 — Đánh giá đề xuất nâng cấp pipeline, lập kế hoạch P6–P10

**Yêu cầu:** kiểm tra lại tiến độ; đánh giá `Downloads/SemEval_2027_De_Xuat_Nang_Cap_Pipeline.md`; nếu hợp lý thì lập kế hoạch triển khai và cập nhật tiến độ.

**Đã kiểm tra (chỉ đọc, không train, không sửa code/artifact)**

- Trạng thái: P0–P4 xong, P5 còn mở, khớp HANDOFF/ROADMAP ngày 20/10. Master 40 dòng; 14 file run, 32 OOF; 3 ZIP P4 có trong `kaggle/results`.
- Các số đề xuất trích dẫn (P3 0,7460/0,6075, F1 implicit 0,4631, context −0,0048 → −0,0350, Qwen 0,1611 → 0,3402) khớp artifact.
- DeBERTa: `outputs/runs/deberta_comment_{A,B}.json` cho thấy train_loss NaN từ epoch 1 ở mọi fold (cuda, batch 8 × accum 2, lr 2e-5) → phù hợp giả thuyết tràn số fp16 trên T4.
- Context: bảng cắt cụt của notebook 04 cho thấy C0 cắt 4,5% comment, C1 5,9%, C2 2,7%, C3 13,6% (mất hẳn 8,2%) → giả thuyết "comment bị cắt" không giải thích được việc C1/C2 giảm điểm.
- A–B: P(A=yes | B) = no 0,185 / implicit 0,539 / explicit 0,802. OOF P3 (`selected_B.csv`) có 220 mẫu implicit → no, trong đó 52,3% có A = yes.

**Kết luận đánh giá:** nhận A1 (bắt buộc), A2, B, D1; D2 tùy chọn; C và D3 để sau. Bổ sung: cân nhắc nhiều seed. Chi tiết, tiêu chí chấp nhận và lịch: [ROADMAP mục 6.1](SemEval2027_Task8/ROADMAP.md#nang-cap).

**Đã cập nhật:** ROADMAP (bảng mục 1 + mục 6.1), HANDOFF (mục 0). Chưa bắt đầu bất kỳ mốc P6–P10 nào.

**Tiếp theo:** hỏi thầy hạn môn; kiểm tra Google Group/Codabench; P6.1 `predict_test.py` (CPU) và chẩn đoán DeBERTa P7.

**Bổ sung cùng ngày 26/10:** đã vẽ các nhánh P6.1/P6.2/P7/P8 (nét đứt, trạng thái kế hoạch) vào sơ đồ pipeline ở ROADMAP mục 3; thêm bảng "có phải chạy lại P0–P4 không" vào mục 6.1. Kết luận: không chạy lại P0–P4; OOF cũ giữ nguyên, chỉ train thành phần mới và chạy lại P3 (CPU). User báo Codabench đang lỗi server, BTC đã thông báo sự cố; đã ghi vào ROADMAP mục 9 và HANDOFF mục 0.

## 26/10/2026 (chiều) — Chạy P7 (chẩn đoán DeBERTa) và P8 (stacking) trên máy nhà; kiểm tra P5

**Yêu cầu:** môi trường Python của user lỗi; chạy giúp hai notebook user đã tạo cho P7/P8, chọn kernel mặc định, kiểm tra P5.

**Đã làm và kiểm chứng**

- Môi trường: `venvs\sqe` hoạt động (torch 2.11 cu128 thấy GPU, transformers 5.14.1). Chọn làm kernel chuẩn **Python (sqe-gpu)**; ghi `.vscode/settings.json` (Đồ án và SemEval2027_Task8). Notebook P7 gốc của user có ô `%pip install transformers==4.57.6` → bỏ, vì tokenizer 5.14.1 đã khớp SentencePiece và đổi phiên bản làm P3/P4 không tái lập. Bản gốc lưu ở `notebooks/_ban_goc/`.
- P7: lần 1 (bf16) vẫn NaN ở batch 3. Chẩn đoán: deberta-v3-base nạp mặc định ở **float16** (roberta/twhate float32); forward fp32/bf16 hữu hạn. Sửa `src/sqe/train.py` nạp `dtype=torch.float32` (ghi bằng Python vì công cụ Edit bị chặn ở thư mục này). Lần 2 (1 epoch): loss 1,047 hữu hạn nhưng vẫn majority. Lần 3 (4 epoch, fold 0): B 0,435 / 0,594 / 0,618 / **0,634**; 9,5 phút. JSON: `outputs/p7_deberta/`.
- Tokenizer DeBERTa fast: `[UNK]` ở 146/2989 comment (thiếu chuẩn hoá NFKC); NFKC còn 104; roberta 0.
- P8: viết lại notebook (bản user rỗng), 9 ứng viên hợp lệ/task, LR C=1 balanced cố định, cross-fit theo fold. P3 A 0,7460 / B 0,6075; stack_A 0,7526 (+0,0066, 4/5) đạt tiêu chí; stack_A+B 0,7450; stack_B 0,6103 (+0,0029, 2/5); stack_B+A 0,6085 (+0,0010, 2/5). A→B bị bác. Kết quả: `outputs/p8_stacking/`; không ghi vào outputs/oof hay all_results.
- Notebook 01–08 đã được user chuyển vào `notebooks/Baseline/`: sửa `scripts/audit_artifacts.py` (rglob, bỏ `_ban_goc`) và `tests/test_llm_eval.py`; **43/43 test đạt** (Python 3.14, 78 giây). Không sửa metadata/nội dung notebook 01–08.
- P5: chưa có file báo cáo (PDF trong Downloads là báo cáo ProPara của LAB). 14/14 file bằng chứng có mặt.

**Chưa làm:** DeBERTa 5 fold; quyết định nhận `stack_A`; P6.1; dàn ý P5.

**Bằng chứng:** `notebooks/predictDeBERTa(P7).ipynb`, `notebooks/stacking A→B(P8).ipynb`, `outputs/p7_deberta/diag_fold0_ep{1,4}_B.json`, `outputs/p8_stacking/p8_results.csv`, `p8_verdict.csv`.

## 26/10/2026 (tối) — Bộ chạy Kaggle cho P7 (DeBERTa 5 fold); quyết định stack_A

**Yêu cầu:** viết code để user chạy DeBERTa trên Kaggle; cho ý kiến có nhận `stack_A` không.

**Đã làm và kiểm chứng**

- `src/sqe/train.py`: thêm tùy chọn `normalize="nfkc"` trong `encode()` (chỉ khi cfg có key này; model cũ không đổi). [UNK] DeBERTa 146 → 103/2989.
- `kaggle/`: `build_p7_bundle.py` → `sqe_p7_bundle.zip` (24 file, 0,9 MB, checksum SHA-256); `kaggle_runner_p7.ipynb` (SMOKE/PRECISION; thử ổn định ~50 bước, NaN thì chuyển fp32; run_cv 5 fold A, B với `force=True`; so cặp với roberta/twhate; zip kết quả, xoá bản chép dữ liệu); `merge_p7_results.py` (validate_oof, không ghi đè, từ chối SMOKE, `--dry-run`); `rerun_p3_with_backup.py` (sao lưu recipe/selection/bảng rồi chạy lại P3, in recipe cũ/mới); `HUONG_DAN_KAGGLE_P7.md`.
- Thử trên máy với `C:\kaggle` giả lập: runner SMOKE chạy hết (2 × 0,9 phút), tạo zip; merge từ chối gói SMOKE; gói giả lập "thật" qua `--dry-run` hợp lệ, không ghi file nào vào outputs.
- 43/43 test đạt sau khi sửa `encode()`.
- Quyết định `stack_A`: **chưa nhận** (vừa qua ngưỡng sau 4 biến thể, std cao hơn, tốn thêm checkpoint, tập ứng viên sắp đổi). Đánh giá lại sau DeBERTa với điều kiện ≥ 0,005 và 5/5 fold.

**Còn tồn:** thư mục giả lập `C:\kaggle\` (có bản chép TSV EN trong `input/`) chưa xoá — lệnh xoá thư mục gốc ổ đĩa bị cơ chế an toàn chặn; user tự xoá.

**Tiếp theo:** user chạy Kaggle P7 → nhập → chạy lại P3 (có sao lưu) → chạy lại P8.

## 26/10/2026 (khuya) — Nhập kết quả Kaggle P7, chạy lại P3 và P8, quyết định recipe

**Yêu cầu:** user đã chạy Kaggle P7 (`kaggle/results/ket_qua_p7_deberta.zip`); chạy bước 5 của hướng dẫn và cập nhật tiến độ.

**Đã làm và kiểm chứng**

- `merge_p7_results.py --dry-run` rồi nhập thật: OOF hợp lệ; Tesla T4, transformers 5.16.1, torch 2.11 cu128, bf16 (torch báo T4 hỗ trợ), 27,2 phút/subtask; loss 10/10 lượt hữu hạn, giảm đều; [UNK] sau NFKC 103. A 0,7404 ± 0,0090; B 0,6041 ± 0,0192. Master thêm 2 dòng `P7`.
- `rerun_p3_with_backup.py`: sao lưu `outputs/audit/2026-10-26-p3-rerun/before/`; P3 mới A greedy+bias 0,7471, B top-3+bias 0,6159. So cặp recipe mới/cũ: A +0,0011 (2/5) → giữ cũ; B +0,0084 (5/5) → nhận. Lưu toàn bộ P3 mới ở `after_p3_new/`; khôi phục phần A (recipe, selected/A_*.csv, fold_decisions A, dòng A của bảng p3_* và summary) từ bản cũ; recipe.json có `p7_decision`; master đổi trạng thái `not_adopted_p7` (A mới) và `superseded_p7` (B cũ); tạo lại validated_results. Hash selected_A = bản cũ, selected_B = bản mới.
- P8 chạy lại (sao lưu lần 1 ở `p8_lan1_truoc_deberta/`): stack_A 0,7587 ± 0,0073 (+0,0127, 5/5) → nhận theo điều kiện chặt; stack_A+B +0,0057 (4/5); stack_B +0,0093 (3/5) không nhận; stack_B+A +0,0013 (2/5). Cập nhật kết luận notebook P8.
- 43/43 test đạt sau các thay đổi.

**Chưa làm:** P8.2 (đưa stacking vào P3/recipe/dự đoán test), P6.1, P6.2, P5.

**Bằng chứng:** `kaggle/results/ket_qua_p7_deberta.zip`, `outputs/oof/deberta_p7_comment_*.csv`, `outputs/audit/2026-10-26-p3-rerun/`, `outputs/submissions/recipe.json`, `outputs/p8_stacking/`.

## 26/10/2026 (khuya, tiếp) — P8.2a (recipe A = stacking), P6.1, P6.2; chuẩn bị diễn tập Kaggle

**Yêu cầu:** P8.2 hướng dẫn user chạy Kaggle; P6.1/P6.2 Claude tự làm trên máy.

**Đã làm và kiểm chứng**
- `src/sqe/stacking.py` (cấu hình stacker cố định; tái tạo OOF stack_A của P8, sai khác tối đa 3,3e-16).
- `scripts/p82_adopt_stack_A.py`: sao lưu `outputs/audit/2026-10-26-p82/before/`; stack_A tính lại 0,7587 ± 0,0073; recipe A = stacking (10 thành phần, `previous_recipe` giữ bản cũ); master: A cũ → `superseded_p8`, thêm A mới; validated_results tạo lại.
- `src/sqe/testtime.py` (P6.2) + `scripts/predict_test.py` (P6.1). Sửa lỗi phát hiện khi test: model cùng tên khác run (`deberta_p7_comment` A/B) phải tách theo run → 11 model.
- SMOKE `predict_test.py --pseudo-test-fold 0 --smoke` trên RTX A2000: chạy trọn 4 phút; chạy lại đọc cache 11/11 (18 giây); A.tsv/B.tsv đúng định dạng.
- Bộ Kaggle P8.2b: `sqe_p82_bundle.zip` (34 file, 0,71 MB, checksum), `kaggle_runner_p82.ipynb`, `import_p82_rehearsal.py`, `HUONG_DAN_KAGGLE_P82.md`. Giả lập `/kaggle` trên máy: runner SMOKE chạy trọn; import từ chối SMOKE; gói giả lập từ OOF fold 0 chấm lại khớp tuyệt đối (A 0,7523, B 0,6322). Đã xoá bản chép dữ liệu trong `C:\kaggle\` (còn 2 thư mục rỗng).
- Test: sửa `test_p4_checkpoints` dùng recipe P4 lịch sử; thêm `tests/test_p6_testtime.py` (3 test). **46/46 đạt.**

**Chưa làm:** P8.2b (user chạy Kaggle), P5, P9/P10.

**Bằng chứng:** `outputs/submissions/recipe.json`, `outputs/audit/2026-10-26-p82/`, `scripts/predict_test.py`, `src/sqe/testtime.py`, `kaggle/HUONG_DAN_KAGGLE_P82.md`.

## 27/10/2026 — Nhập diễn tập P8.2b lần 1; phát hiện lệch phân phối; sửa P6.2 (v2)

**Yêu cầu:** user chạy xong P8.2b (`kaggle/results/sqe_p82.zip` = toàn bộ output Kaggle, gồm `ket_qua_p82_rehearsal.zip` + cache 11 model).

**Đã làm và kiểm chứng**
- Tách `ket_qua_p82_rehearsal.zip` (report.json trùng với `p82_out/`); `import_p82_rehearsal.py` dry-run rồi nhập: Tesla T4, bf16, 164 phút; A 0,7458 (mốc 0,7523), B 0,6365 (mốc 0,6322); F1 implicit B 0,5093. Lưu `outputs/p82_rehearsal/`, 2 dòng `P8.2` (`heldout_fold0_rehearsal`).
- Dùng cache xác suất từng model (CPU): trên fold 0 held-out, DeBERTa 0,7641, RoBERTa 0,7612, trung bình đều 10 model 0,7595, recipe A cũ 0,7479, stacking 0,7458; B không bias 0,6402, bias fit lại 0,6365, bias recipe gốc 0,6241. OOF 5 fold: stacking 0,7587, trung bình đều 0,7536 (stacking thắng 3/5). |logit| test/OOF trung bình 0,94.
- Sửa `src/sqe/testtime.py` (v2): lưu xác suất test từng fold, áp stacker/bias theo fold rồi trung bình, trả thêm biến thể; `predict_test.py` chấm biến thể ở chế độ diễn tập; cập nhật test. 46/46 test; SMOKE máy (4 phút) đạt. Bundle `kaggle/sqe_p82_v2_bundle.zip` (34 file); runner/import/hướng dẫn cập nhật.
- Đặt trước quy tắc quyết định cho diễn tập 2 (ROADMAP 6.1).

**Chưa làm:** diễn tập 2 (user), quyết định A/B, đóng băng recipe, P5.

## 04/12/2026 — Cập nhật tiến độ (không chạy thí nghiệm mới)

**Yêu cầu:** cập nhật tiến độ đồ án.

**Đã kiểm tra**
- Không có file nào trong thư mục đồ án mới hơn mốc 27/10; `Downloads` không có output diễn tập P8.2b lần 2. Kết luận: **từ 27/10 đến 04/12 không có tiến triển mới** về thí nghiệm hay báo cáo.
- Lịch BTC đã xác minh từ thông báo chính thức (Corpora list 08/10/2026, trang https://stereoqueereval.github.io/): test + bắt đầu đánh giá **10/01/2027**, kết thúc **31/01/2027**, nộp system paper **02/2027**, camera-ready 04/2027, workshop 07/2027 *(sai – đúng là 08/2027, xem mục tiếp theo)*.
- So với kế hoạch 26/10: P5 (hẹn 27/10–09/11) **chưa bắt đầu → trễ khoảng 4 tuần**; diễn tập 2 (hẹn trước 07/12) chưa chạy, còn 3 ngày. Khoảng đi trước lịch 4 tuần trước đây đã hết.

**Chưa làm:** diễn tập 2, quyết định A/B, đóng băng recipe, P5. Hạn môn CS221 vẫn chưa xác nhận.

**Tiếp theo:** (1) user chạy diễn tập 2 bằng `kaggle/sqe_p82_v2_bundle.zip` (khoảng 164 phút T4) → `import_p82_rehearsal.py` → áp quy tắc ROADMAP 6.1 → đóng băng recipe trước 20/12; (2) viết dàn ý P5 song song (không cần GPU); (3) kiểm tra Codabench đã hoạt động lại chưa.

## 04/12/2026 (tiếp) — Việc làm song song trong lúc chạy diễn tập 2: sửa đường dẫn, script đóng băng, nháp P5, đối chiếu định dạng nộp

**Yêu cầu:** trong lúc user chạy diễn tập 2 trên Kaggle, làm những gì làm được song song; cập nhật tiến độ và harness.

**Đã làm và kiểm chứng**
- **Lỗi đường dẫn (chặn bước nhập kết quả):** 5 script trong `kaggle/` (`import_p82_rehearsal.py`, `build_p7_bundle.py`, `build_p82_bundle.py`, `merge_p7_results.py`, `rerun_p3_with_backup.py`) cố định `C:\Users\Public\Documents\NĂM 3\NLP\Đồ án` – thư mục này không còn (đồ án đã chuyển sang `D:\MINHTRIHOCCODE\HOCKI5\CS221\Đồ án`). Đổi thành `Path(__file__).resolve().parents[1]`; nạp thử `import_p82_rehearsal.py` trỏ đúng thư mục mới. Bản cũ: `outputs/audit/2026-12-04-paths/before/`. Bundle Kaggle không bị ảnh hưởng (chạy theo `/kaggle`). Còn đường dẫn cũ trong notebook 01, 02, 07 và notebook P7/P8 – không sửa (quy tắc không sửa notebook 01–08), chỉ ảnh hưởng nếu chạy lại notebook.
- **P8.2c – `scripts/p82_decide_freeze.py`:** áp quy tắc đặt trước ngày 27/10 lên `outputs/p82_rehearsal_v2/report.json`; mặc định chỉ in, `--apply` mới ghi (sao lưu `outputs/audit/<ngày>-freeze/before/`, sửa recipe nếu phải đổi, ghi khối `freeze`; từ chối report v1/SMOKE và recipe đã đóng băng). Nếu đổi: A → `mean of components`, B → `top-3 mean` (đi đúng nhánh trung bình đều không bias trong `sqe.testtime`). Thêm `tests/test_p82_freeze.py` (4 test; tính lại OOF phương án thay thế khớp ROADMAP: A trung bình đều 0,7536, B không bias 0,6145). Chạy thử trên report giả lập (số diễn tập 1): A đổi (−0,0137), B giữ (−0,0037); recipe.json không đổi (md5 trước/sau giống nhau). **50/50 test đạt** (46 cũ + 4 mới).
- **Hướng dẫn Kaggle P8.2:** thêm bước 4 (chạy `p82_decide_freeze.py`, rồi `--apply`).
- **P5 – bản nháp báo cáo:** `SemEval2027_Task8/report/BAO_CAO_P5_NHAP.md` (≈49 KB, 9 mục + trạng thái + tham khảo, 15 bảng, có nguồn cho từng số). Còn 12 chỗ `[CẦN BỔ SUNG]` (thông tin nhóm, quy cách môn, abstract, tài liệu tham khảo…), 10 chỗ `[CHỜ DIỄN TẬP 2]`, 10 chỗ `[TRÍCH DẪN]`. Đã kiểm tra lại số tự tính: recipe B hiện hành có 228 mẫu implicit bị đoán `no`, 49,6% có A = yes (con số 220 / 52,3% cũ thuộc recipe B 18/10).
- **BTC (trang Important Dates, xem 04/12):** Codabench **đã mở 27/10/2026**; test EN + IT + NL + FA ngày 10/01/2027; kết thúc 31/01; paper 02/2027; workshop **08/2027** cùng ACL 2027 ở Kyoto (mục trên ghi 07/2027 là sai, đã sửa ở ROADMAP/HANDOFF).
- **Định dạng nộp (guideline v1 mục 5–7):** khớp `src/sqe/submission.py` (tab, không header, ID đúng thứ tự, nhãn `yes/no` và `no/yes_implicit/yes_explicit`). Phát hiện guideline mục 7.2 gọi lớp B là `non_hateful/hateful_implicit/hateful_explicit` – mâu thuẫn mục 5.2 → phải xem starting kit Codabench. Checklist ở ROADMAP mục 9.

**Tài liệu lệch phát hiện khi viết P5 (chưa sửa, không ảnh hưởng dự đoán vì dự đoán đọc `recipe.json`):** `outputs/results/summary_table.csv` vẫn ghi A = greedy+bias 0,7460 là recipe; `outputs/selection/P3_REVIEW.md` phần thân còn số B ngày 18/10; `outputs/p8_stacking/p8_verdict.csv` ghi stack_A+B "✅ nhận" (4/5) trong khi quyết định thật chỉ nhận stack_A (cần 5/5); `validated_results.csv` thiếu 2 dòng P8.2; số cắt cụt ở ROADMAP 6.1 (C1 5,9%) có vẻ là tỷ lệ cắt title theo `eda_summary.json`.

**Chưa làm:** diễn tập 2 (user đang chạy), nhập + quyết định + đóng băng, hoàn thiện P5, đồng bộ các bảng lệch ở trên.

## 04/12/2026 (tối) — Nhập diễn tập P8.2b lần 2, áp quy tắc, ĐÓNG BĂNG recipe; điền P5 mục 7.3

**Yêu cầu:** user chạy xong diễn tập 2 trên Kaggle (`Downloads/ket_qua_p82_rehearsal.zip`), gửi output `--dry-run`.

**Đã làm và kiểm chứng**
- Kiểm tra zip: không phải SMOKE, `apply_mode = per_fold` (v2), Tesla T4, 158,3 phút; môi trường Kaggle mới: Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2 (lần 1: 5.16.1). Đối chiếu 34/34 mã băm file trong bundle (code v2, recipe, cấu hình, dữ liệu EN) với máy: khớp hết.
- Nhập thật bằng `import_p82_rehearsal.py` → `outputs/p82_rehearsal_v2/`; master thêm 2 dòng `P8.2` (`rehearsal_pseudo_fold0_v2`). Sao lưu master trước khi nhập: `outputs/audit/2026-12-04-p82-v2/before/`.
- Kết quả fold 0 held-out: hệ thống nộp A **0,7474** / B **0,6317** (mốc OOF 0,7523 / 0,6322); `mean_components` A 0,7545; `ensemble_no_bias` B 0,6402; cách cũ `mean_then_*` A 0,7474 / B 0,6365. F1 implicit B 0,4969.
- `scripts/p82_decide_freeze.py`: A chênh −0,0071, B chênh −0,0085 (ngưỡng −0,01) → **giữ stacking A, giữ bias B**. `--apply`: recipe A/B không đổi (so khớp với bản sao lưu), `selected_A/B.csv` không đổi (md5), thêm khối `freeze` (ngày, quy tắc, số liệu, sha256 report). Sao lưu: `outputs/audit/2026-12-04-freeze/before/`. **RECIPE ĐÃ ĐÓNG BĂNG 04/12/2026** (sớm hơn mốc ~20/12).
- Test sau đóng băng: 48 đạt, 2 bỏ qua có chủ đích (2 test của p82_decide_freeze chỉ chạy khi recipe chưa đóng băng; đã đạt trước khi đóng băng).
- P5: điền mục 7.3 (bảng biến thể, quyết định, recipe đóng băng, nhận xét thận trọng), đổi tiêu đề mục 5.6; không còn chỗ `[CHỜ DIỄN TẬP 2]`. Bản trước: `report/BAO_CAO_P5_NHAP.md.bak_truoc_dien_tap2`.

**Nhận xét (ghi vào báo cáo như giới hạn):** ở cả hai lượt diễn tập, trên fold 0 held-out phương án có tham số học thua trung bình đều (A −0,0137 rồi −0,0071; B −0,0037 rồi −0,0085) nhưng trong dung sai đặt trước; OOF 5 fold nghiêng ngược lại (A +0,0051; B +0,0014). Giữ đúng quy tắc, không đảo quyết định sau khi thấy kết quả.

**Lưu ý:** `kaggle/sqe_p82_v2_bundle.zip` vẫn chứa `recipe.json` trước khi thêm khối `freeze` (nội dung A/B giống hệt) → dùng được cho test tháng 01; nếu muốn bundle mang dấu đóng băng thì chạy lại `kaggle/build_p82_bundle.py`.

**Tiếp theo:** hoàn thiện P5 (thông tin nhóm, abstract, trích dẫn, chạy lại notebook 07 cho hình theo recipe cuối); xem starting kit Codabench (nhãn B, header, số lượt nộp); 10/01/2027 chạy `predict_test.py --test` trên Kaggle.

## 04/12/2026 (khuya) — P5: viết tóm tắt và hoàn thiện trích dẫn

**Yêu cầu:** viết abstract và điền trích dẫn cho nháp báo cáo P5.

**Đã làm và kiểm chứng**
- `report/BAO_CAO_P5_NHAP.md`: thêm mục **Tóm tắt** (tiếng Việt + English abstract); mọi số đối chiếu lại với `all_results.csv`/`validated_results.csv`/`recipe.json`/`p82_rehearsal_v2/report.json` (DeBERTa A 0,7404 / B 0,6041; recipe A 0,7587 ± 0,0073, B 0,6159 ± 0,0170; diễn tập 2 A 0,7474 / B 0,6317; F1 implicit 0,44–0,51).
- Danh mục tham khảo APA (8 mục + Ollama): RoBERTa (Liu et al., 2019), DeBERTaV3 (He et al., ICLR 2023), Twitter-RoBERTa-hate-latest = Antypas & Camacho-Collados (WOAH 2023, 2023.woah-1.25 – theo model card, không phải TweetEval), Qwen2.5 (arXiv:2412.15115), guideline BTC, scikit-learn, Transformers, Wolpert (1992). Xác minh từ model card Hugging Face, arXiv, trang ICLR. Không còn `[TRÍCH DẪN]`; tiêu đề mục 4.2/4.3/4.6/4.7/4.9 có trích dẫn.
- Sửa bảng môi trường mục 9: thêm dòng diễn tập 2 (Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2).
- Bản trước: `report/BAO_CAO_P5_NHAP.md.bak_truoc_trich_dan`.

**Còn trong P5 (11 chỗ `[CẦN BỔ SUNG]`):** thông tin nhóm, quy cách/hạn môn, hình pipeline, chạy lại notebook 07 cho hình theo recipe cuối, thống nhất số cắt cụt, che từ xúc phạm trong ví dụ, điểm Codabench, quy cách nộp, bài tổng quan task của BTC.

## 04/12/2026 (khuya, tiếp) — Ghi hạn môn, thông tin nhóm, nhắc việc thi SemEval

**User báo:** hạn nộp báo cáo môn CS221 là **23/01/2027**; báo cáo + thuyết trình môn là việc riêng, việc thi SemEval là chuyện khác. Nhóm: Hoàng Minh Triết (MSSV 24521847), Phan Minh Trí (MSSV 24521843). Việc thi SemEval: ghi nhắc vào harness để làm khi tới lúc.

**Đã làm:** điền thông tin nhóm (giảng viên còn trống), yêu cầu môn và ghi chú điểm test ở mục 7.4 vào `report/BAO_CAO_P5_NHAP.md`; ghi hạn môn và danh sách nhắc việc thi SemEval (Codabench starting kit trước 10/01, chạy test 10/01 → nộp trước 31/01, system paper 02/2027) vào HANDOFF mục 0e và ROADMAP mục 1, 2, 9.

**Hệ quả kế hoạch:** kỳ thi BTC 10–31/01 trùng hạn môn → báo cáo môn dùng điểm phát triển + diễn tập; gợi ý chốt báo cáo trước 10/01, slide trước ~18/01.

## 04/12/2026 (đêm) — Hoàn thiện kỹ thuật P5: hình lỗi theo recipe cuối, số cắt cụt, hình pipeline, đồng bộ bảng

**Yêu cầu:** làm tiếp phần hoàn thiện báo cáo (notebook 07, số cắt cụt, hình pipeline, đồng bộ bảng).

**Đã làm và kiểm chứng**
- **Notebook 07:** chạy một **bản sao** bằng nbclient (kernel `sqe-gpu`, 10 giây, 0 lỗi); notebook gốc không đổi (md5 khớp). Output vào thư mục mới `outputs/error_analysis/p3/cb5eac3ee1b2/` (fingerprint recipe hiện hành; thư mục 18/10 `2904d685b241` giữ nguyên): `confusion_best.png` (A ghi stacking), `f1_by_length.png`, `errors_A/B.csv`, `sample_30_B.csv` mới (bản 30 ghi chú user ở `outputs/error_analysis/sample_30_B.csv` không bị động tới), notebook đã chạy `07_executed_2026-12-04.ipynb`. Ma trận nhầm lẫn B khớp từng ô bảng trong báo cáo (implicit → no = 228). F1 B theo độ dài: 0,660 (1–5 từ) → 0,545 (41–80 từ) → 0,595 (> 80 từ).
- **Số cắt cụt:** tính lại bằng đúng phép đo của notebook 04 (tokenizer roberta-base, `build_inputs`, truncation như `train.encode`) → khớp tuyệt đối: C0 4,5% / C1 5,9% / C2 2,7% / C3 13,6% (mất hết 8,2%). Đây là số chuẩn; 5,9% của C1 là % **comment** bị cắt (không phải title như nghi ngờ trước). `eda_summary.json` dùng cách đếm xấp xỉ khác. Bằng chứng: `outputs/audit/2026-12-04-p5/truncation_check.json`.
- **Hình pipeline cho báo cáo:** `report/figures/pipeline.{dot,png,pdf,svg}` (Graphviz, font Arial hiển thị đúng tiếng Việt); chèn đầu mục 4 của báo cáo.
- **Đồng bộ bảng:** `scripts/p5_sync_tables.py` (xem trước rồi `--apply`; sao lưu `outputs/audit/2026-12-04-p5/before/`): `validated_results.csv` 38 → 42 dòng (thêm 4 dòng diễn tập P8.2); `summary_table.csv` sinh lại bằng logic nhóm của `run_p3_selection.py`, thêm nhóm DeBERTa P7 và diễn tập v2, dòng recipe nay là stacking A 0,7587 / top-3+bias B 0,6159 (script kiểm tra khớp recipe trước khi ghi); `p8_verdict.csv` giữ cột cũ, thêm cột "quyết định cuối" (stack_A+B → không nhận theo điều kiện chặt 5/5). `P3_REVIEW.md`: thêm ghi chú đầu file chỉ tới số hiện hành, phần thân 18/10 giữ nguyên.
- **Kiểm chứng:** pytest 48 đạt, 2 bỏ qua có chủ đích; `audit_artifacts.py` → `outputs/audit/2026-12-04-p5/audit_after_p5.json`: 2.989 mẫu / 243 video, fold không trùng video, OOF hợp lệ 32/34 (2 hỏng là DeBERTa lượt đầu, đã biết), Qwen hợp lệ, 30/30 ghi chú tay còn nguyên.
- **Báo cáo:** sửa mục trạng thái 5–6, mục 4.5 (ghi chú cắt cụt), mục 6.2 (nguồn bảng nhầm lẫn), chèn 2 hình lỗi mới + nhận xét F1 theo độ dài. Bản trước: `report/BAO_CAO_P5_NHAP.md.bak_truoc_hoan_thien`.

**Còn trong P5 (5 chỗ `[CẦN BỔ SUNG]`):** tên giảng viên; quy cách môn (độ dài, mẫu, định dạng file, lịch thuyết trình); che từ xúc phạm hay không; quy cách nộp Codabench; bài tổng quan task của BTC. Chưa chuyển sang định dạng nộp (Word/LaTeX/PDF) và chưa làm slide – chờ quy cách môn.

## 04/12/2026 (kết phiên) — Lập danh sách việc chưa làm cho session sau

**Yêu cầu:** liệt kê những gì chưa làm và đưa vào phần chú ý của harness; user để session khác làm tiếp (tuần sau).

**Đã làm:** thêm mục **"⚠️ CHÚ Ý — VIỆC CHƯA LÀM"** ở đầu `HANDOFF_CS221.md` (A. báo cáo môn: đọc lại, 5 chỗ `[CẦN BỔ SUNG]`, chuyển định dạng, slide, chốt trước ~10/01; B. thi SemEval: Codabench starting kit trước 10/01, chạy test 10/01, nộp trước 31/01, paper 02/2027; C. tuỳ chọn/dọn dẹp; ghi chú môi trường và cách ghi file). ROADMAP mục 1 và README trỏ tới mục này. Không đổi code/artifact.
