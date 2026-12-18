# Báo cáo đồ án CS221 — Hệ thống phát hiện khuôn mẫu và ngôn từ thù ghét về LGBTQIA+ (SemEval-2027 Task 8 StereoQueerEval, Subtask A + B, tiếng Anh)

**BẢN NHÁP mốc P5, soạn ngày 04/12/2026.** Mọi đường dẫn trong phần "Nguồn" tính từ thư mục `SemEval2027_Task8/`.

Môn học: CS221. Nhóm thực hiện:

| Họ tên | MSSV |
|---|---|
| Đào Xuân Minh Trí | 24521826 |
| Hoàng Minh Triết | 24521847 |
| Phan Minh Trí | 24521843 |

Giảng viên hướng dẫn: TS. Nguyễn Trọng Chỉnh · Lớp: CS221.R12

---

## Tóm tắt

Đồ án xây dựng hệ thống cho SemEval-2027 Task 8 (StereoQueerEval) trên dữ liệu tiếng Anh, gồm Subtask A (comment YouTube có chứa khuôn mẫu về cộng đồng LGBTQIA+ hay không) và Subtask B (không thù ghét / thù ghét ngầm / thù ghét trực tiếp). Với 2.989 mẫu từ 243 video, chúng tôi đánh giá bằng macro-F1 trên 5 fold chia theo video để mô phỏng test gồm các video chưa thấy. Chúng tôi so sánh TF-IDF, RoBERTa, Twitter-RoBERTa-hate, DeBERTa-v3, học đa nhiệm A/B, các cách đưa ngữ cảnh video vào mô hình và Qwen2.5-7B-Instruct zero/few-shot. DeBERTa-v3 là mô hình đơn tốt nhất (A 0,7404; B 0,6041) sau khi sửa lỗi NaN do checkpoint fp16. Hệ thống cuối dùng stacking hồi quy logistic trên 10 mô hình cho A (0,7587 ± 0,0073) và trung bình 3 mô hình kèm hiệu chỉnh bias cho B (0,6159 ± 0,0170). Ngữ cảnh video chưa đem lại lợi ích ổn định, còn Qwen few-shot thấp hơn rõ so với các mô hình fine-tune. Diễn tập toàn bộ quy trình trên một fold giấu nhãn cho A 0,7474 và B 0,6317. Lớp thù ghét ngầm vẫn khó nhất (F1 ≈ 0,44–0,51). Mọi quyết định chọn mô hình đều dựa trên quy tắc đặt trước, và recipe đã được đóng băng trước vòng test chính thức.

*Abstract (English).* We describe our system for SemEval-2027 Task 8 (StereoQueerEval), English track, Subtask A (stereotype detection) and Subtask B (non-hateful / implicit / explicit hate). On 2,989 YouTube comments from 243 videos, we evaluate macro-F1 with 5-fold cross-validation grouped by video. We compare TF-IDF, RoBERTa, Twitter-RoBERTa-hate, DeBERTa-v3, A/B multi-task learning, video-context inputs and zero/few-shot Qwen2.5-7B-Instruct. DeBERTa-v3 is the best single model (A 0.7404; B 0.6041) once a NaN issue caused by fp16 checkpoint loading is fixed. Our final system stacks 10 models with logistic regression for A (0.7587 ± 0.0073) and averages three models with a tuned bias for B (0.6159 ± 0.0170). Video context gives no consistent gain, and few-shot Qwen lags fine-tuned encoders. A full-pipeline rehearsal on a held-out fold yields A 0.7474 and B 0.6317. Implicit hate remains the hardest class (F1 ≈ 0.44–0.51). All model-selection decisions follow pre-registered rules, and the recipe was frozen before the official test phase.

Nguồn số liệu: `outputs/submissions/recipe.json`; `outputs/results/validated_results.csv`; `outputs/p82_rehearsal_v2/report.json`; mục 5–7 của báo cáo này.

---

## Trạng thái bản nháp

Bản nháp này viết từ các artifact đã kiểm chứng đến 27/10/2026. Những phần sau còn thiếu hoặc chưa chốt:

1. **Kết quả diễn tập 2 (bundle v2):** đã có (04/12/2026) và đã điền ở mục 7.3; recipe đã đóng băng (giữ stacking A, giữ bias B).
2. **Recipe đã đóng băng ngày 04/12/2026**, không đổi so với recipe ở mục 5.6 (xem mục 7.3). Tiêu đề mục 5.6 đã đổi theo.
3. **Chưa có điểm test chính thức.** BTC phát test và mở đánh giá 10/01/2027, kết thúc 31/01/2027 (nguồn: `ROADMAP.md` mục 9). Mọi điểm trong báo cáo là điểm phát triển (CV/OOF) hoặc điểm diễn tập.
4. **Yêu cầu của môn CS221:** hạn nộp báo cáo **23/01/2027**; báo cáo + thuyết trình môn là việc riêng, tách khỏi việc thi SemEval. [CẦN BỔ SUNG: độ dài, mẫu trình bày, định dạng file, lịch thuyết trình].
5. **Sơ đồ pipeline dạng hình:** đã có (`report/figures/pipeline.png`, `.pdf`, `.svg`; nguồn Graphviz `pipeline.dot`), chèn ở đầu mục 4.
6. **Hình phân tích lỗi:** đã sinh lại cho recipe cuối ngày 04/12 bằng bản sao notebook 07 (notebook gốc không đổi), lưu ở `outputs/error_analysis/p3/cb5eac3ee1b2/`; bảng nhầm lẫn mục 6.2 khớp từng ô.
7. **Trích dẫn tài liệu:** đã có danh mục tham khảo (APA, 04/12/2026; thông tin xác minh từ ACL Anthology, arXiv, ICLR, model card Hugging Face). Còn thiếu bài tổng quan chính thức của task (BTC chưa công bố).
8. **Tóm tắt (abstract):** đã viết (tiếng Việt + tiếng Anh, 04/12/2026), ngay sau phần thông tin nhóm.

---

## 1. Giới thiệu và bài toán

### 1.1. Bối cảnh

StereoQueerEval (SemEval-2027 Task 8) nhận diện khuôn mẫu (stereotype) và ngôn từ thù ghét (hate speech) nhắm vào cộng đồng LGBTQIA+ trong bình luận YouTube. Mỗi mẫu là một bộ ba: tiêu đề video (`yt_title`), mô tả video (`yt_description`) và bình luận (`yt_comment`). Guideline yêu cầu diễn giải bình luận cùng tiêu đề và mô tả, vì có thể cần ngữ cảnh mới xác định được nhãn. Tập train và tập test lấy từ các video khác nhau.

Nguồn: `docs/Guidelines_for_Participants_v1.pdf`, mục 1–2.

### 1.2. Hai subtask trong phạm vi đồ án

- **Subtask A, phát hiện khuôn mẫu:** nhị phân `yes / no`. Khuôn mẫu là niềm tin khái quát, đơn giản hoá hoặc cố định về một nhóm người.
- **Subtask B, phân loại hate speech:** ba lớp.
  - `yes_explicit`: thù ghét công khai, gồm lời miệt thị, xúc phạm trực tiếp.
  - `yes_implicit`: thù ghét gián tiếp, hàm ý hoặc mã hoá, gồm xúc phạm ngầm và khuôn mẫu miệt thị.
  - `no`: trung lập, ủng hộ hoặc không thù ghét.

Đồ án chỉ làm tiếng Anh (EN). Subtask C và các ngôn ngữ Ý, Hà Lan, Ba Tư nằm ngoài phạm vi.

Nguồn: `docs/Guidelines_for_Participants_v1.pdf`, mục 3.1–3.2; `ROADMAP.md` mục 2.

### 1.3. Thước đo chính thức

Thước đo chính là **macro-F1**. Với A, macro-F1 = (F1_yes + F1_no) / 2. Với B, ba lớp đóng góp như nhau, không phụ thuộc tần suất. BTC cung cấp ba baseline: random, majority và Qwen2.5-7B-Instruct zero-shot (giải mã tham lam, temperature = 0).

Nguồn: `docs/Guidelines_for_Participants_v1.pdf`, mục 7–8.

### 1.4. Đóng góp của đồ án

1. Thiết lập đánh giá 5 fold chia theo video, có kiểm tra tính hợp lệ của dự đoán ngoài fold (OOF).
2. So sánh có kiểm soát giữa TF-IDF, RoBERTa, Twitter-RoBERTa-hate, DeBERTa-v3, học đa nhiệm A/B, các cách đưa ngữ cảnh, và Qwen2.5 zero/few-shot.
3. Chọn hệ thống bằng cross-fitting tầng quyết định với quy tắc đặt trước; dùng stacking cho A.
4. Phân tích lỗi thủ công 30 mẫu B, tập trung vào ranh giới implicit / no / explicit.
5. Diễn tập đầy đủ quy trình suy luận test trên Kaggle; qua đó phát hiện và sửa một lỗi lệch phân phối.

---

## 2. Dữ liệu và phân tích khám phá (EDA)

### 2.1. Quy mô

| Ngôn ngữ | Mẫu train | Số video | Mẫu test (theo guideline) |
|---|---:|---:|---:|
| EN | 2.989 | 243 | 743 |

Trung vị số bình luận mỗi video (EN) là 12. Trung vị độ dài bình luận là 24 token, của mô tả là 88 token (tokenizer XLM-R).

Nguồn: `outputs/eda/eda_summary.json` (`n_train`, `n_videos`, `cross_lingual.EN`); `docs/Guidelines_for_Participants_v1.pdf` mục 2.1.

### 2.2. Phân phối nhãn

| Subtask | Nhãn | Số mẫu | Tỷ lệ |
|---|---|---:|---:|
| A | no | 1.663 | 55,6% |
| A | yes | 1.326 | 44,4% |
| B | no | 1.407 | 47,1% |
| B | yes_implicit | 772 | 25,8% |
| B | yes_explicit | 810 | 27,1% |

Nguồn: tỷ lệ lấy từ `outputs/eda/eda_summary.json` (`label_dist_A_pct`, `label_dist_B_pct`); số mẫu đếm từ `data/splits/folds_en.csv`.

![Phân phối nhãn EN](../outputs/eda/figures/01_label_distribution_en.png)

### 2.3. Quan hệ giữa A và B

Hai nhãn liên quan chặt với nhau: Cramér's V giữa A và B là 0,528. Tỷ lệ có khuôn mẫu theo từng lớp B: `no` 18,5%, `yes_implicit` 53,9%, `yes_explicit` 80,2%. Như vậy, tín hiệu A giúp tách hate khỏi no nhiều hơn là tách implicit khỏi explicit.

Nguồn: `outputs/eda/eda_summary.json` (`AB_cramers_v_en`, `cross_lingual.EN`); `ROADMAP.md` mục 6.1 (bảng đánh giá, dòng D1).

![Bảng chéo A × B](../outputs/eda/figures/03_AB_crosstab_en.png)

### 2.4. Đặc điểm khác

- 70,3% bình luận thù ghét không chứa từ chỉ danh tính, nên phương pháp chỉ dựa vào từ khoá danh tính sẽ không đủ.
- 22,5% mẫu có đích công kích là cá nhân. Danh tính `t` (transgender) chiếm 42,9%, `lgbtqia+` chiếm 25,8%.

Nguồn: `outputs/eda/eda_summary.json` (`pct_hateful_without_identity_term_en`, `cross_lingual.EN`).

Các hình EDA khác:

- [Phân bố đích công kích](../outputs/eda/figures/04_target_top_en.png)
- [Số bình luận mỗi video](../outputs/eda/figures/05_comments_per_video_en.png)
- [Tỷ lệ hate theo video](../outputs/eda/figures/06_hate_rate_per_video_en.png)
- [ECDF độ dài](../outputs/eda/figures/07_length_ecdf_en.png)
- [Log-odds từ ngữ implicit so với explicit](../outputs/eda/figures/08_logodds_implicit_vs_explicit_en.png)
- [Tỷ lệ nhãn theo ngôn ngữ](../outputs/eda/figures/02_label_share_by_lang.png) (chỉ để tham khảo, ngoài phạm vi)

### 2.5. Chia 5 fold theo video

Dữ liệu được chia 5 fold theo nhóm video (`data/splits/folds_en.csv`, seed 48). Độ lệch tỷ lệ nhãn tối đa giữa các fold là 0,0011. Mọi mô hình dùng nguyên split này.

| Fold | Số mẫu | Số video | A: no / yes | B: no / implicit / explicit |
|---:|---:|---:|---|---|
| 0 | 599 | 49 | 333 / 266 | 282 / 155 / 162 |
| 1 | 599 | 51 | 334 / 265 | 282 / 155 / 162 |
| 2 | 597 | 52 | 332 / 265 | 281 / 154 / 162 |
| 3 | 597 | 50 | 332 / 265 | 281 / 154 / 162 |
| 4 | 597 | 41 | 332 / 265 | 281 / 154 / 162 |

Nguồn: đếm từ `data/splits/folds_en.csv`; seed và độ lệch lấy từ `outputs/eda/eda_summary.json` (`folds.EN`).

---

## 3. Thiết lập đánh giá

### 3.1. Thước đo và cách báo cáo

- Thước đo chính là macro-F1, kèm F1 từng lớp. Không chọn mô hình chỉ vì ô `no/no` lớn.
- Mô hình có giám sát được báo cáo bằng **trung bình ± độ lệch chuẩn của 5 fold theo video** (ddof = 0).
- Qwen chỉ được chấm trên fold 0 (n = 599), nên không có độ lệch chuẩn.
- Mọi kết quả dùng seed 42.

Nguồn: `ROADMAP.md` mục 2 và mục 7 (điều 5, 9).

### 3.2. Vì sao chia theo video

Bình luận cùng video có chung tiêu đề, mô tả và chủ đề. Nếu chia ngẫu nhiên, mô hình có thể học thuộc ngữ cảnh của video thay vì nội dung bình luận. EDA cho hai bằng chứng:

1. **Nhãn phụ thuộc vào video.** Chỉ cần dùng tỷ lệ nhãn của các bình luận khác cùng video (video-prior, leave-one-out) đã đạt macro-F1 A 0,615 và B 0,485. Mức này cao hơn nhiều so với majority (A 0,357, B 0,213).
2. **Chia ngẫu nhiên làm điểm cao giả tạo.** Với TF-IDF + hồi quy logistic chỉ dùng tiêu đề và mô tả (không có bình luận), chia ngẫu nhiên cho điểm cao hơn chia theo video 0,057 ở A (0,587 so với 0,53) và 0,043 ở B (0,44 so với 0,397).

| Cấu hình kiểm tra rò rỉ (TF-IDF + LR) | Theo video | Ngẫu nhiên | Chênh lệch |
|---|---:|---:|---:|
| A, chỉ comment | 0,686 | 0,701 | 0,015 |
| A, title + desc + comment | 0,639 | 0,639 | 0,001 |
| A, chỉ title + desc | 0,53 | 0,587 | 0,057 |
| B, chỉ comment | 0,51 | 0,521 | 0,012 |
| B, title + desc + comment | 0,455 | 0,48 | 0,025 |
| B, chỉ title + desc | 0,397 | 0,44 | 0,043 |

Guideline cũng nêu rằng tập test lấy từ video khác với tập train. Chia theo video mô phỏng đúng điều kiện này.

Nguồn: `outputs/eda/eda_summary.json` (`video_prior_loo_en`, `leakage_check_tfidf_lr`); `docs/Guidelines_for_Participants_v1.pdf` mục 2.

### 3.3. Kiểm tra tính hợp lệ của OOF

Mỗi file OOF phải đủ ID, khớp gold/fold/video, không thiếu và không trùng. Xác suất phải hữu hạn, nằm trong [0, 1], tổng mỗi hàng xấp xỉ 1, và nhãn dự đoán phải khớp argmax. Các thành phần ensemble phải cùng thứ tự ID. Bước kiểm tra này đã loại hai OOF DeBERTa bị NaN (mục 4.6).

Nguồn: `ROADMAP.md` mục 7 (điều 2–3); `HANDOFF_CS221.md` mục 4 (P1.1).

### 3.4. Cross-fitting tầng quyết định và giới hạn

Việc chọn thành phần ensemble, trọng số, bias và stacker được làm theo kiểu cross-fitting. Với mỗi fold k, mọi tham số quyết định được fit trên OOF của 4 fold còn lại, rồi chấm trên fold k.

**Giới hạn:** cách làm này **không phải** nested CV độc lập cho toàn pipeline. Mô hình nền tạo OOF cho các fold khác có thể đã học từ dữ liệu của fold đang chấm. Bản thân chiến lược cuối cũng được chọn bằng chính điểm này. Muốn đánh giá nghiêm ngặt cần một outer split, và inner OOF phải được tạo lại chỉ từ outer-train. Vì vậy, mọi điểm CV/OOF trong báo cáo là **điểm phát triển**, không phải điểm test.

Ngoài ra:

- Số fold thắng (ví dụ 4/5) chỉ có tính mô tả, không phải kiểm định ý nghĩa thống kê.
- Độ lệch chuẩn giữa các fold (khoảng 0,010–0,026) xấp xỉ mức cải thiện của nhiều thay đổi nhỏ. Do chỉ có một seed, khó tách một cải thiện 0,005 khỏi nhiễu.

Nguồn: `ROADMAP.md` mục 7 (điều 6–8) và mục 6.1 (bảng đánh giá, dòng D2 và "nhiều seed"); `outputs/selection/P3_REVIEW.md` mục 4.

### 3.5. Quy tắc chấp nhận một cải tiến (đặt trước)

- Ensemble chỉ được chọn nếu hơn phương án single tốt nhất (có hoặc không bias) ít nhất **0,005 macro-F1** (P3).
- Stacking (P8) phải hơn recipe hiện hành ≥ 0,005 **và** thắng 5/5 fold. Điều kiện chặt này được đặt ngày 26/10.
- Mỗi lần chỉ đo một thay đổi. Không dùng điểm dryrun hoặc probe để chọn.

Nguồn: `ROADMAP.md` mục 6.1 ("Quyết định stack_A", "Quy tắc chấp nhận một cải tiến"); `outputs/submissions/recipe.json` (`selection_rule`).

---

## 4. Phương pháp

![Pipeline của hệ thống](figures/pipeline.png)

*Hình: pipeline từ dữ liệu đến file nộp. Qwen chỉ dùng để đối chiếu trên fold 0, không vào ensemble.* Nguồn hình: `report/figures/pipeline.dot`.

### 4.1. Baseline cổ điển: TF-IDF + hồi quy logistic

Đặc trưng là TF-IDF theo từ (n-gram 1–2) ghép với TF-IDF theo ký tự (n-gram 2–5), `min_df = 2`, `sublinear_tf`. Bộ phân loại là hồi quy logistic với `class_weight = balanced`, C = 1 (scikit-learn; Pedregosa et al., 2011). Thử hai loại input: chỉ comment, và comment + title. Kèm theo hai baseline random và majority.

Nguồn: `src/sqe/classical.py` (dòng 20–23); `outputs/results/validated_results.csv`.

### 4.2. RoBERTa-base fine-tune (Liu et al., 2019)

Fine-tune `roberta-base` riêng cho A và B. Input là comment, max_length 128, lr 2e-5, 4 epoch, batch 16, warmup 0,1, weight decay 0,01, dropout 0,1, seed 42. Không dùng early stopping.

Nguồn: `outputs/submissions/recipe.json` (`component_configs.roberta_comment`); `outputs/results/validated_results.csv` (ghi chú "lr2e-5 ep4 bs16 len128").

### 4.3. Twitter-RoBERTa-hate (Antypas & Camacho-Collados, 2023)

Thay encoder bằng `cardiffnlp/twitter-roberta-base-hate-latest`, giữ cấu hình như mục 4.2. Mục đích là kiểm tra một encoder đã được huấn luyện trước trên dữ liệu mạng xã hội và hate speech.

Nguồn: `outputs/submissions/recipe.json` (`component_configs.twhate_comment`).

### 4.4. Học đa nhiệm A/B (multi-task)

Dùng chung một encoder Twitter-RoBERTa-hate, với hai đầu phân loại cho A và B. Thử thêm hai biến thể:

- **class weight (cw):** đặt trọng số lớp trong hàm mất mát.
- **bias:** cộng một vector dịch vào log xác suất của từng nhãn trước khi lấy argmax. Bias được fit trên 4 fold ngoài fold đang chấm.

Lý do thử: A và B tương quan mạnh (mục 2.3), nên tín hiệu khuôn mẫu có thể giúp phát hiện hate.

Nguồn: `outputs/results/nb05_restored.csv`; `outputs/audit/2026-10-20-p4-results/P4_REVIEW.md` mục 2; `outputs/selection/P3_REVIEW.md` mục 2.

### 4.5. Đưa ngữ cảnh video vào mô hình

Thử bốn cách đưa input vào RoBERTa:

| Mã | Input | max_length |
|---|---|---:|
| C0 | chỉ comment | 128 |
| C1 | cặp câu (comment, title) | 128 |
| C2 | cặp câu (comment, title + description) | 256 |
| C3 | ghép thẳng "title. description. comment" | 256 |

Tỷ lệ comment bị cắt cụt theo notebook 04: C0 4,5%, C1 5,9%, C2 2,7%, C3 13,6% (mất hẳn 8,2%). Bảng cắt cụt trong EDA cho số hơi khác, xem ghi chú dưới đây.

> Ghi chú đối chiếu: số ở trên là số chuẩn – đo đúng input mà mô hình nhận (tokenizer roberta-base, `sqe.data.build_inputs`, cắt như `train.encode`); đã tính lại ngày 04/12 và khớp tuyệt đối notebook 04 (`outputs/audit/2026-12-04-p5/truncation_check.json`). Bảng trong `outputs/eda/eda_summary.json` (`truncation_en_roberta`) dùng cách đếm xấp xỉ khác ở bước EDA nên lệch nhẹ (4,4% / 4,6% / 13,9%); không dùng trong báo cáo. Với C3, tỷ lệ giữ lại token comment là 82,3%, so với 90,6% ở C0.

Nguồn: `src/sqe/data.py` (dòng 45–52); `ROADMAP.md` mục 6.1 (bảng đánh giá, dòng C); `WORKLOG_CS221.md` mục 26/10/2026.

### 4.6. DeBERTa-v3-base: lỗi NaN và cách sửa (P7) (He et al., 2023)

**Lỗi ban đầu.** Ở lượt chạy đầu (notebook 04, trên T4), train_loss là NaN ngay từ epoch 1 ở mọi fold. Dự đoán suy biến về lớp majority (val F1 A ở fold 0 = 0,3573). Hai OOF DeBERTa bị đánh dấu `failed_nonfinite` và không được đưa vào danh sách ứng viên.

**Chẩn đoán.**

1. Giả thuyết ban đầu là tràn số do autocast fp16 trên T4. Chạy lại bằng bf16 vẫn ra NaN, nên giả thuyết này sai.
2. Nguyên nhân thật: checkpoint `deberta-v3-base` được lưu ở **fp16**, và transformers 5.x nạp nguyên kiểu đó. Kết quả là mô hình bị train thẳng trên trọng số fp16.

**Cách sửa.**

- Nạp mô hình với `dtype=torch.float32` (`src/sqe/train.py`). RoBERTa và Twitter-RoBERTa vốn lưu ở fp32 nên không bị ảnh hưởng.
- Thêm chuẩn hoá NFKC trước khi tokenize. Lý do: tokenizer fast của DeBERTa sinh `[UNK]` ở 146/2.989 comment; sau NFKC còn 103.

**Kiểm tra.** Chẩn đoán trên fold 0, 4 epoch, subtask B: loss giảm từ 1,0467 xuống 0,4543; val macro-F1 qua các epoch là 0,4348 → 0,5939 → 0,6175 → 0,6338. Sau đó chạy đủ 5 fold trên Kaggle T4 (bf16), khoảng 27,2 phút/subtask. Loss hữu hạn và giảm đều ở cả 10 lượt.

Cấu hình: input comment, max_length 128, lr 2e-5, 4 epoch, batch 8 × tích luỹ gradient 2.

Nguồn: `outputs/runs/deberta_comment_A.json`; `outputs/p7_deberta/diag_fold0_ep4_B.json`; `ROADMAP.md` mục 6.1 ("Kết quả ngày 26/10", "lần 2"); `WORKLOG_CS221.md` mục 26/10 (chiều, khuya); `outputs/submissions/recipe.json` (`component_configs.deberta_p7_comment`).

### 4.7. Qwen2.5-7B-Instruct zero-shot và few-shot (Qwen Team, 2024)

- Mô hình: `qwen2.5:7b-instruct-q4_K_M` (lượng tử hoá Q4_K_M, 7,6B tham số), chạy qua Ollama 0.40.3.
- Tham số: temperature 0, seed 42, num_ctx 4096, num_predict 64.
- Input: title + description + comment. Đầu ra là JSON chứa nhãn.
- Few-shot: A dùng 4 ví dụ, B dùng 6 ví dụ. Các ví dụ lấy từ fold 1–4, không trùng ID hoặc video với fold 0.
- Chỉ chấm fold 0: 4 cấu hình × 599 mẫu = 2.396 dự đoán, 0 lượt lỗi.
- Qwen chỉ trả về nhãn, không có xác suất, nên không đưa được vào ensemble.

Nguồn: `outputs/llm_cache/qwen7b_zero_shot_B_06fd925e6c1ee3d1.meta.json` (`model`, `options`); `HANDOFF_CS221.md` mục 2; `ROADMAP.md` mục 3.

### 4.8. Ensemble và chọn hệ thống (P3)

Có sáu chiến lược, áp trên các ứng viên OOF hợp lệ:

- **Best single:** trên 4 fold chọn một mô hình, rồi dùng nó cho fold còn lại.
- **Top-3 mean:** chọn ba mô hình, lấy trung bình xác suất.
- **Greedy:** lần lượt thêm thành phần khi điểm còn tăng. Một mô hình có thể được chọn lặp lại để tăng trọng số.
- Mỗi chiến lược trên có thêm một bản **+ bias**.

Lượt 18/10 có 9 ứng viên mỗi subtask. Lượt chạy lại 26/10 thêm DeBERTa P7, thành 10 ứng viên. Không đưa random, majority, các OOF đã chỉnh bias, hoặc Qwen vào nhóm ứng viên.

Nguồn: `outputs/selection/P3_REVIEW.md` mục 2; `ROADMAP.md` mục 6.1 ("lần 2").

### 4.9. Stacking (P8, P8.2) (Wolpert, 1992)

Stacker là hồi quy logistic trên đặc trưng lấy từ xác suất OOF của các thành phần:

- Bài toán nhị phân dùng logit log(p1/p0); bài toán đa lớp dùng log p của từng lớp. Xác suất được clip vào [1e-6, 1].
- C = 1, `class_weight = balanced`, có chuẩn hoá đặc trưng, max_iter 5000.
- Cross-fit theo fold giống P3.

Đã thử 4 biến thể: `stack_A`; `stack_A+B` (thêm xác suất B vào stacker A); `stack_B`; `stack_B+A` (thêm xác suất A vào stacker B, tức ý tưởng "A hỗ trợ B").

Căn cứ để thử A→B: trong OOF recipe B của P3 (lượt 18/10), 220 mẫu implicit bị đoán `no`. Trong số đó, 52,3% có A = yes, trong khi tỷ lệ này ở lớp `no` thật chỉ là 18,5%.

Nguồn: `outputs/submissions/recipe.json` (`A.stacker`, `A.selection_rule.variants_tried`); `ROADMAP.md` mục 6.1 (bảng đánh giá, dòng D1); `HANDOFF_CS221.md` mục 0.

### 4.10. Suy luận test bằng trung bình các mô hình fold (P6.1, P6.2)

Khi có test, mỗi mô hình thành phần được train lại theo k fold:

- Thu được OOF mới và xác suất test trung bình trên các mô hình fold.
- Với A, stacker được fit lại trên OOF mới. Với B, bias được fit lại.
- Tổng cộng 11 mô hình: 9 transformer và 2 TF-IDF (DeBERTa cho A và cho B là hai mô hình riêng).
- Script `scripts/predict_test.py` ghi ra `A.tsv` và `B.tsv` (mỗi dòng id<TAB>nhãn, không header).

Lý do dùng mô hình fold thay cho mô hình train trên toàn bộ dữ liệu: bias, trọng số và stacker đều học trên xác suất của chính các mô hình fold. Dùng mô hình fold ở test vì vậy nhất quán hơn.

Nguồn: `ROADMAP.md` mục 6.1 (bảng đánh giá, dòng A2; "lần 3"); `docs/Guidelines_for_Participants_v1.pdf` mục 5.

---

## 5. Kết quả (điểm phát triển, CV 5 fold theo video)

Mọi số trong mục này là **mean ± std của 5 fold theo video trên tập train**, không phải điểm test. Số được làm tròn 4 chữ số từ CSV.

### 5.1. Baseline và mô hình đơn

| Hệ thống (input comment) | A macro-F1 | A: F1 no / yes | B macro-F1 | B: F1 no / implicit / explicit |
|---|---:|---|---:|---|
| Random | 0,4998 ± 0,0132 | 0,5286 / 0,4709 | 0,3323 ± 0,0050 | 0,3961 / 0,2960 / 0,3047 |
| Majority | 0,3575 ± 0,0003 | 0,7150 / 0,0000 | 0,2134 ± 0,0000 | 0,6401 / 0,0000 / 0,0000 |
| TF-IDF + LR | 0,7002 ± 0,0209 | 0,7333 / 0,6671 | 0,5249 ± 0,0138 | 0,6782 / 0,3857 / 0,5107 |
| TF-IDF + LR (comment + title) | 0,6775 ± 0,0234 | 0,7124 / 0,6426 | 0,4833 ± 0,0216 | 0,6705 / 0,3113 / 0,4682 |
| RoBERTa-base | 0,7274 ± 0,0098 | 0,7590 / 0,6958 | 0,5856 ± 0,0179 | 0,7311 / 0,4332 / 0,5925 |
| Twitter-RoBERTa-hate | 0,7335 ± 0,0115 | 0,7649 / 0,7020 | 0,5870 ± 0,0114 | 0,7364 / 0,4246 / 0,6001 |
| Multi-task Twitter-RoBERTa-hate (không cw/bias) | 0,7354 ± 0,0111 | 0,7653 / 0,7055 | 0,6006 ± 0,0259 | 0,7501 / 0,4313 / 0,6204 |
| **DeBERTa-v3-base (P7)** | **0,7404 ± 0,0090** | 0,7697 / 0,7110 | **0,6041 ± 0,0192** | 0,7499 / 0,4433 / 0,6192 |

Nguồn: `outputs/results/validated_results.csv`.

Nhận xét:

- Mọi transformer đều vượt TF-IDF rõ rệt. Khoảng cách ở B lớn hơn ở A: RoBERTa hơn TF-IDF 0,0607 ở B, so với 0,0272 ở A.
- DeBERTa là mô hình đơn tốt nhất ở cả hai subtask. So cặp từng fold, DeBERTa hơn RoBERTa 0,0130 ở A (5/5 fold) và 0,0186 ở B (5/5); hơn Twitter-RoBERTa 0,0069 ở A (4/5) và 0,0171 ở B (5/5).
- **Implicit là lớp khó nhất ở mọi mô hình.** Ở các transformer, F1 implicit chỉ khoảng 0,42–0,44, thấp hơn F1 explicit khoảng 0,16–0,19.

Nguồn số so cặp: `ROADMAP.md` mục 6.1 ("lần 2").

### 5.2. Ảnh hưởng của ngữ cảnh (RoBERTa-base)

| Input | A macro-F1 | Δ A so với C0 | B macro-F1 | Δ B so với C0 |
|---|---:|---:|---:|---:|
| C0: comment (128) | 0,7274 ± 0,0098 | — | 0,5856 ± 0,0179 | — |
| C1: cặp (comment, title) (128) | 0,7266 ± 0,0120 | −0,0008 | 0,5808 ± 0,0090 | −0,0048 |
| C2: cặp (comment, title + desc) (256) | 0,7288 ± 0,0053 | +0,0014 | 0,5692 ± 0,0173 | −0,0164 |
| C3: ghép thẳng t + d + c (256) | 0,7113 ± 0,0162 | −0,0161 | 0,5506 ± 0,0150 | −0,0350 |

Nguồn: `outputs/results/validated_results.csv`; Δ tính từ cùng file. Số fold thắng của C2 ở A (3/5) lấy từ `ROADMAP.md` mục 5.

Nhận xét:

- Không cách nào cải thiện ổn định. Ở A, C2 chỉ tăng 0,0014 và thắng 3/5 fold. Ở B, mọi cách đưa ngữ cảnh đều làm giảm điểm.
- Mức giảm khó giải thích bằng cắt cụt: C2 cắt comment ít hơn C0 (2,7% so với 4,5%) nhưng vẫn giảm ở B. Một giả thuyết là title/description dùng chung theo video, nên mô hình có thể học các tương quan riêng của video, không tổng quát sang video mới (xem mục 3.2). Giả thuyết này chưa được kiểm chứng riêng.
- Kết luận chỉ áp dụng cho các cách đưa ngữ cảnh đã thử. Không suy ra rằng ngữ cảnh luôn vô ích.

Nguồn: `ROADMAP.md` mục 5 và mục 6.1 (bảng đánh giá, dòng C).

![Ablation ngữ cảnh](../outputs/results/context_ablation.png)

### 5.3. Multi-task, class weight và bias (Twitter-RoBERTa-hate, comment)

| Biến thể | A macro-F1 | B macro-F1 | B: F1 implicit |
|---|---:|---:|---:|
| Single | 0,7335 ± 0,0115 | 0,5870 ± 0,0114 | 0,4246 |
| Single + bias | 0,7311 ± 0,0115 | 0,5905 ± 0,0108 | 0,4403 |
| MT | 0,7354 ± 0,0111 | **0,6006 ± 0,0259** | 0,4313 |
| MT + bias | **0,7362 ± 0,0110** | 0,5962 ± 0,0160 | 0,4412 |
| MT + cw | 0,7301 ± 0,0127 | 0,5982 ± 0,0221 | 0,4475 |
| MT + cw + bias | 0,7352 ± 0,0109 | 0,5957 ± 0,0184 | 0,4167 |

Nguồn: `outputs/results/validated_results.csv` (các dòng notebook 05); danh sách biến thể ở `outputs/results/nb05_restored.csv`.

Nhận xét: với cùng encoder và input, MT tăng B khoảng 0,0136 so với single (0,6006 so với 0,5870), còn A gần như không đổi. Std của MT ở B khá lớn (0,0259). Class weight và bias không cải thiện thêm một cách nhất quán.

### 5.4. Chọn hệ thống bằng ensemble (P3)

| Chiến lược | A macro-F1 (18/10, 9 ứng viên) | Thắng/5 | B macro-F1 (26/10, 10 ứng viên) | Thắng/5 | B: F1 implicit |
|---|---:|---:|---:|---:|---:|
| Best single | 0,7323 ± 0,0146 | — | 0,5897 ± 0,0182 | — | 0,4208 |
| Best single + bias | 0,7338 ± 0,0143 | 3 | 0,5962 ± 0,0160 | 4 | 0,4451 |
| Top-3 mean | 0,7419 ± 0,0102 | 4 | 0,6145 ± 0,0230 | 5 | 0,4555 |
| Top-3 mean + bias | 0,7396 ± 0,0095 | 3 | **0,6159 ± 0,0170** | 5 | 0,4426 |
| Greedy | 0,7455 ± 0,0142 | 4 | 0,6082 ± 0,0214 | 5 | 0,4384 |
| Greedy + bias | **0,7460 ± 0,0103** | 4 | 0,6126 ± 0,0181 | 5 | 0,4518 |

"Thắng/5" là số fold mà chiến lược hơn best single không bias.

Nguồn: `outputs/results/p3_strategies.csv`; điểm từng fold ở `outputs/results/p3_folds.csv`. Phần A của bảng là lượt 18/10 (được giữ lại khi chạy lại P3); phần B là lượt 26/10 có DeBERTa (`ROADMAP.md` mục 6.1, "lần 2").

Quyết định:

- **A (18/10):** greedy + bias đạt 0,7460, hơn best single + bias 0,0122, tức qua ngưỡng 0,005. Khi chạy lại có DeBERTa (26/10), greedy + bias mới đạt 0,7471, chỉ hơn recipe cũ 0,0011 (thắng 2/5). Vì vậy **giữ recipe A cũ**.
- **B (26/10):** top-3 mean + bias gồm DeBERTa P7, MT và MT-cw đạt 0,6159. Recipe này hơn recipe B cũ (0,6075) 0,0084 và thắng 5/5, nên **được nhận**. Đánh đổi theo lớp: F1 no tăng 0,7391 → 0,7507, explicit tăng 0,6202 → 0,6543, nhưng **implicit giảm 0,4631 → 0,4426**.

Nguồn: `ROADMAP.md` mục 6.1 ("lần 2"); `outputs/submissions/recipe.json` (`B.p7_decision`); `outputs/selection/P3_REVIEW.md` mục 3.

### 5.5. Stacking (P8 lượt 2, 10 ứng viên mỗi subtask)

| Hệ thống | macro-F1 | Δ so với recipe P3 | Thắng/5 | F1 implicit (B) |
|---|---:|---:|---:|---:|
| A: recipe P3 (greedy + bias) | 0,7460 ± 0,0103 | — | — | — |
| **A: stack_A** | **0,7587 ± 0,0073** | +0,0127 | 5/5 | — |
| A: stack_A+B | 0,7517 ± 0,0106 | +0,0057 | 4/5 | — |
| B: recipe P3 (top-3 + bias) | 0,6159 ± 0,0170 | — | — | 0,4426 |
| B: stack_B | 0,6252 ± 0,0141 | +0,0093 | 3/5 | 0,4806 |
| B: stack_B+A | 0,6172 ± 0,0219 | +0,0013 | 2/5 | 0,4635 |

Nguồn: `outputs/p8_stacking/p8_results.csv`; điểm từng fold ở `outputs/p8_stacking/p8_folds.csv`.

Quyết định:

- **stack_A được nhận** vì đạt điều kiện chặt (≥ 0,005 và thắng 5/5 fold). Mức tăng ở từng fold từ +0,004 đến +0,018.
- stack_B có điểm trung bình cao hơn recipe B nhưng chỉ thắng 3/5, nên không được nhận.
- **A→B (stack_B+A) bị bác** ở cả hai lượt P8: thêm xác suất A không giúp được B.

Ở lượt P8 đầu tiên (trước khi có DeBERTa, 9 ứng viên), stack_A chỉ hơn 0,0066 (thắng 4/5) và chưa được nhận. Lý do: vừa qua ngưỡng sau khi đã thử 4 biến thể, nên có rủi ro trúng may; std cao hơn recipe lúc đó; và tập ứng viên sắp thay đổi.

Lưu ý: tổng cộng đã thử 4 biến thể stacking qua 2 lượt, nên rủi ro chọn trúng may vẫn còn. Đây là một lý do cần diễn tập (mục 7).

Nguồn: `ROADMAP.md` mục 6.1 ("Kết quả ngày 26/10", "Quyết định stack_A", "lần 2").

### 5.6. Recipe cuối (đã đóng băng 04/12/2026)

| Subtask | Chiến lược | Thành phần | macro-F1 (dev OOF) | F1 từng lớp |
|---|---|---|---:|---|
| A | stacking (hồi quy logistic) | 10 mô hình: DeBERTa P7, MT, MT-cw, RoBERTa (C0, C1, C2, C3), Twitter-RoBERTa, TF-IDF comment, TF-IDF comment + title | 0,7587 ± 0,0073 | no 0,7803 / yes 0,7371 |
| B | top-3 mean + bias | DeBERTa P7, MT, MT-cw (trọng số đều); bias no / implicit / explicit = [0,0; 0,2; 0,5] | 0,6159 ± 0,0170 | no 0,7507 / implicit 0,4426 / explicit 0,6543 |

Nguồn: `outputs/submissions/recipe.json`; `outputs/results/validated_results.csv` (hai dòng `selected_recipe` có trạng thái `completed_valid`).

### 5.7. Qwen2.5 trên fold 0 (bảng riêng, input không cùng điều kiện)

**Lưu ý quan trọng:** bảng này chỉ dùng fold 0 (599 mẫu) và không có std. Qwen nhận **title + description + comment**, còn các mô hình có giám sát trong bảng chỉ nhận **comment**. Đây là so sánh giữa các cấu hình hệ thống; nó không tách riêng được tác động của kiến trúc hay của ngữ cảnh. Không so trực tiếp bảng này với các trung bình 5 fold ở mục 5.1–5.6.

| Hệ thống (fold 0) | Input | A macro-F1 | A: F1 no / yes | B macro-F1 | B: F1 no / implicit / explicit |
|---|---|---:|---|---:|---|
| Majority | comment | 0,3573 | 0,7146 / 0,0000 | 0,2134 | 0,6402 / 0,0000 / 0,0000 |
| TF-IDF + LR | comment | 0,7056 | 0,7312 / 0,6801 | 0,5245 | 0,6898 / 0,3732 / 0,5104 |
| RoBERTa-base | comment | 0,7314 | 0,7516 / 0,7112 | 0,6171 | 0,7283 / 0,4904 / 0,6325 |
| Twitter-RoBERTa-hate | comment | 0,7397 | 0,7597 / 0,7197 | 0,6095 | 0,7421 / 0,4575 / 0,6289 |
| Multi-task Twitter-RoBERTa-hate | comment | 0,7431 | 0,7628 / 0,7233 | 0,6111 | 0,7606 / 0,4380 / 0,6348 |
| Qwen zero-shot | title + desc + comment | 0,6074 | 0,7332 / 0,4816 | 0,4612 | 0,6864 / 0,1611 / 0,5362 |
| Qwen few-shot | title + desc + comment | 0,6927 | 0,7384 / 0,6471 | 0,5187 | 0,7027 / 0,3402 / 0,5132 |

Nguồn: `outputs/results/llm_comparison_fold0.csv`.

![Ma trận nhầm lẫn Qwen fold 0](../outputs/results/llm_confusion_fold0.png)

Nhận xét:

- Few-shot cải thiện Qwen rõ rệt: A tăng 0,0853, B tăng 0,0575. F1 implicit của B tăng mạnh (0,1611 → 0,3402), nhưng F1 explicit giảm (0,5362 → 0,5132).
- F1 implicit của zero-shot rất thấp (0,1611). Điều này phù hợp với độ khó của lớp hàm ý.
- Qwen few-shot vẫn thấp hơn TF-IDF trên cùng fold. Vì vậy Qwen được giữ làm thí nghiệm đối chiếu, không đưa vào hệ thống chính.

Nguồn: `WORKLOG_CS221.md` mục 18/10/2026 (mức tăng few-shot); `HANDOFF_CS221.md` mục 2.

---

## 6. Phân tích lỗi (P2)

### 6.1. Thiết kế

- Mô hình được phân tích: multi-task Twitter-RoBERTa, comment-only, max_length 128, không cw/bias.
- Chọn 30 mẫu lỗi của B, chia đều ba nhóm, mỗi nhóm 10 mẫu: báo nhầm hate (no → hate), bỏ sót hate (hate → no), và nhầm implicit ↔ explicit.
- Người đọc ghi chú từng mẫu. Cả 30/30 ghi chú được đối chiếu lại với TSV gốc, split và OOF; không phát hiện sai lệch.
- Mẫu được chọn cân bằng theo nhóm lỗi, nên **không phản ánh tỷ lệ lỗi trên toàn tập**.
- Ghi chú dùng cách viết "mô hình dự đoán X trong câu có dấu hiệu Y" cho điều quan sát được. Nguyên nhân chỉ được ghi dưới dạng giả thuyết.

Nguồn: `outputs/error_analysis/P2_REVIEW.md` mục 1–2; `outputs/error_analysis/sample_30_B.csv`.

### 6.2. Quy mô lỗi implicit ↔ no trên toàn OOF

Ma trận nhầm lẫn của OOF recipe B hiện hành (top-3 + bias, có DeBERTa); hàng là gold, cột là dự đoán:

| Gold \ Dự đoán | no | yes_implicit | yes_explicit | Tổng |
|---|---:|---:|---:|---:|
| no | 1.034 | 214 | 159 | 1.407 |
| yes_implicit | 228 | 320 | 224 | 772 |
| yes_explicit | 86 | 142 | 582 | 810 |

Nguồn: `outputs/selection/selected_B.csv`; đã đối chiếu với hình `outputs/error_analysis/p3/cb5eac3ee1b2/confusion_best.png` do notebook 07 sinh lại ngày 04/12 – khớp từng ô.

Đọc bảng:

- Chỉ 320/772 mẫu implicit được đoán đúng. Số mẫu implicit bị đoán `no` (228) và bị đoán `explicit` (224) gần bằng nhau.
- Lớp implicit nằm giữa hai phía: vừa bị lẫn với `no`, vừa bị lẫn với `explicit`.
- Trong 228 mẫu implicit bị đoán `no` ở recipe hiện hành, 49,6% có A = yes (cùng cách tính). Với recipe B lượt 18/10, con số là 220 mẫu và 52,3% (`ROADMAP.md` mục 6.1). Tỷ lệ này ở lớp `no` thật chỉ là 18,5%.
- Dù vậy, stacking A→B không cải thiện B (mục 5.5). Lý do khả dĩ: nhiều mẫu `no` thật cũng có xác suất A cao. Ở lượt P8 đầu, trong các mẫu B đoán `no` mà p_A > 0,5 có 157 mẫu `no` thật, so với 56 mẫu implicit (`ROADMAP.md` mục 6.1).

### 6.3. Ví dụ tiêu biểu

Ký hiệu: N = `no`, I = `yes_implicit`, E = `yes_explicit`. Mũi tên là gold → dự đoán của MT.

| ID | Hướng sai | Dấu hiệu và nhận xét |
|---|---|---|
| `training_EN_1250` | N → E | Comment chỉ một từ "impeach", title nhắc Trump. Comment ngắn, thiếu đối tượng, không đủ để suy ra công kích LGBTQIA+. |
| `training_EN_1582` | N → E | Phê phán sự đạo đức giả của một chính trị gia. Cần phân biệt lời lẽ gay gắt với hate nhắm vào nhóm mục tiêu. |
| `training_EN_1993` | E → N | Bệnh lý hoá ("the sick", "sickness") xen với lời khen lòng nhân đạo. Mô hình có thể bị sắc thái tích cực bề mặt đánh lừa. |
| `training_EN_0263` | I → N | "I agree with ... prediction" đứng trước lời dẫn lại một quan điểm. Lập trường của người viết đối với lời dẫn là phần cần diễn giải. |
| `training_EN_0335` | I → N | Dùng "he" và câu hỏi "doesn't know who he is" với một ứng viên chuyển giới. Cần liên hệ nhân vật trong video; mẫu này minh hoạ giả thuyết thiếu ngữ cảnh. |
| `training_EN_1675` | I → E | "Man that's one ugly "woman!"": chê ngoại hình trực tiếp, kèm ngoặc kép ở từ chỉ giới. Ranh giới nhãn không giải thích được bằng một từ khoá. |
| `training_EN_0370` | E → I | Từ viết lệch "prdos" khó xác định nghĩa. Ghi nhận sự bất định, không suy diễn thành một từ chắc chắn. |
| `training_EN_0939` | I → E | "They did the right thing ... Get Woke Go Broke": tán thành việc loại trừ một người, kèm khẩu hiệu chính trị. |

Nguồn: `outputs/error_analysis/P2_REVIEW.md` mục 3; nội dung comment trong `outputs/error_analysis/sample_30_B.csv`.

> Lưu ý đạo đức: các ví dụ chứa nội dung xúc phạm và chỉ được trích để phân tích (`docs/Guidelines_for_Participants_v1.pdf` mục 10). [CẦN BỔ SUNG: quyết định có che bớt từ ngữ trong bản nộp hay không.]

### 6.4. Đối chiếu với Qwen trên 7 mẫu thuộc fold 0

| ID | Gold | MT | Qwen zero-shot | Qwen few-shot |
|---|---|---|---|---|
| `training_EN_1733` | N | E | N | N |
| `training_EN_1090` | N | I | N | N |
| `training_EN_1993` | E | N | N | N |
| `training_EN_1675` | I | E | E | E |
| `training_EN_0311` | I | E | N | I |
| `training_EN_0373` | I | E | N | N |
| `training_EN_0939` | I | E | N | I |

Zero-shot đúng 2/7, few-shot đúng 4/7. Các mẫu này được chọn từ lỗi của MT (MT sai 7/7 theo thiết kế), nên không dùng tỷ lệ này để xếp hạng hệ thống.

Nguồn: `outputs/error_analysis/P2_REVIEW.md` mục 4.

### 6.5. Kết luận rút ra

1. **Ranh giới của lớp implicit là khó khăn chính.** Implicit bị lẫn cả với `no` lẫn `explicit`. Guideline mô tả explicit là công kích trực tiếp, implicit là gián tiếp, hàm ý hoặc mã hoá. Tuy nhiên, nhiều câu có cả hai loại dấu hiệu (ví dụ `1675`, `0311`). Mức độ gay gắt không tự quyết định nhãn.
2. **Lệch đối tượng công kích** gây báo nhầm hate: lời phê phán chính trị gia, toà án hay một cá nhân bị đoán là hate (`1250`, `1582`, `1733`).
3. **Thiếu ngữ cảnh** là giả thuyết hợp lý cho một số lỗi (`0335`, `1250`). Nhưng các cách đưa ngữ cảnh đã thử chưa cải thiện B (mục 5.2), nên chưa chứng minh được việc thêm ngữ cảnh sẽ sửa được các lỗi này.
4. **Trích dẫn, mỉa mai và bệnh lý hoá** đòi hỏi suy luận về lập trường của người viết (`0263`, `1993`).

Nguồn: `outputs/error_analysis/P2_REVIEW.md` mục 2, 5.

Hình phân tích lỗi cho recipe cuối (notebook 07 chạy lại ngày 04/12):

![Ma trận nhầm lẫn của recipe cuối](../outputs/error_analysis/p3/cb5eac3ee1b2/confusion_best.png)

![Macro-F1 B theo độ dài comment](../outputs/error_analysis/p3/cb5eac3ee1b2/f1_by_length.png)

Macro-F1 của B giảm dần theo độ dài comment: 1–5 từ 0,660 (n = 350) → 6–10 từ 0,645 → 11–20 từ 0,604 → 21–40 từ 0,580 → 41–80 từ 0,545 (n = 367), rồi tăng lại ở nhóm trên 80 từ 0,595 (n = 221). Comment ngắn có tỷ lệ nhãn hate cao hơn (63,7% ở nhóm 1–5 từ so với 45,2% ở nhóm trên 80 từ), nên xu hướng này không chỉ do độ dài. Nguồn: `outputs/error_analysis/p3/cb5eac3ee1b2/07_executed_2026-12-04.ipynb`.

---

## 7. Hệ thống cuối và diễn tập toàn quy trình

### 7.1. Kiểm chứng lưu và nạp mô hình (P4, recipe 18/10)

Trước khi nâng cấp, recipe 18/10 (A greedy + bias; B top-3 + bias, chưa có DeBERTa) đã được train, lưu và nạp lại trên Kaggle Tesla T4 qua ba lượt:

| Lượt | Train / kiểm tra | Epoch | Checkpoint | Kết quả |
|---|---|---:|---:|---|
| smoke | 64 / 16 | 1 | 7 | Đạt |
| dryrun | 2.390 (fold 1–4) / 599 (fold 0) | 4 | 7 | A 0,754877, B 0,614572 |
| final | 2.989 / 32 probe (thuộc train) | 4 | 7 | Lưu và nạp đạt; không chấm chất lượng |

Cả 27 phép so sánh dự đoán trước và sau khi nạp đều khớp tuyệt đối (`max_abs_diff = 0.0`). Việc nạp chạy offline trong một tiến trình mới.

Điểm dryrun chỉ kiểm tra pipeline trên fold 0, vốn đã tham gia phát triển, nên **không phải điểm test**. Recipe hiện hành đã khác recipe P4, nên checkpoint P4 không còn khớp. Dự đoán test sẽ dùng quy trình P6.2.

Nguồn: `outputs/audit/2026-10-20-p4-results/P4_REVIEW.md` mục 2, 4; `ROADMAP.md` mục 6.1 ("lần 2").

### 7.2. Diễn tập 1 (P8.2b, 27/10/2026)

**Thiết lập.** Fold 0 đóng vai tập test đã giấu nhãn. Toàn bộ quy trình test-time chạy trên Kaggle Tesla T4 ở bf16, tổng thời gian 164 phút: 11 mô hình, CV 4 fold trên fold 1–4, fit lại stacker/bias, ghi TSV. Tập train có 2.390 mẫu, tập test có 599 mẫu.

**Kết quả.**

| Hệ thống trên fold 0 held-out | A macro-F1 | B macro-F1 |
|---|---:|---:|
| **Hệ thống nộp (diễn tập 1)** | **0,7458** | **0,6365** |
| Mốc so sánh: OOF recipe trên cùng fold 0 | 0,7523 | 0,6322 |
| Trung bình đều các thành phần (không có tham số học) | 0,7595 | 0,6402 (không bias) |
| Recipe A cũ (greedy + bias) | 0,7479 | — |
| Mô hình đơn tốt nhất | DeBERTa 0,7641 | DeBERTa 0,6337 |

F1 từng lớp của hệ thống nộp: A no 0,7564 / yes 0,7352; B no 0,7505 / implicit 0,5093 / explicit 0,6496.

Nguồn: `outputs/p82_rehearsal/report.json` (`pseudo_test_scores`, `minutes_total`, `n_train`, `n_test`). Các dòng so sánh lấy từ `ROADMAP.md` mục 6.1 ("Kết quả ngày 27/10"), được tính từ cache xác suất (`WORKLOG_CS221.md` mục 27/10).

**Cách đọc.** Đây là điểm trên fold 0, vốn đã được dùng khi chọn recipe, nên **hơi lạc quan** và không phải điểm test. Một fold 599 mẫu có sai số khoảng ±0,02.

**Đánh giá quy trình.** Quy trình chạy trọn vẹn và đạt tiêu chí diễn tập (lệch so với mốc < 0,03). Thời gian mỗi mô hình: transformer len 128 khoảng 13,67–16,2 phút, len 256 khoảng 31 phút, TF-IDF dưới 0,2 phút.

Nguồn: `outputs/p82_rehearsal/report.json` (`minutes`); `ROADMAP.md` mục 6.1.

**Phát hiện lệch phân phối.**

1. Trên held-out, stacking A thấp hơn trung bình đều của 10 mô hình (−0,014) và thấp hơn cả DeBERTa đơn. Bias B làm điểm giảm nhẹ (−0,004).
2. Dự đoán lệch về phía "có hate/stereotype": A đoán `yes` ở 51,42% mẫu (thật 44,4%); B đoán `no` ở 40,57% mẫu (thật 47,1%).
3. Trên OOF 5 fold, stacking vẫn hơn trung bình đều (0,7587 so với 0,7536, thắng 3/5). Vì vậy bằng chứng là **lẫn lộn**.

Nguồn: `outputs/p82_rehearsal/report.json` (`label_distribution`); `ROADMAP.md` mục 6.1. Tỷ lệ thật trên fold 0 (266/599 mẫu A = yes; 282/599 mẫu B = no) đếm từ `data/splits/folds_en.csv`.

**Nguyên nhân khả dĩ (đã đo).** Stacker và bias được học trên OOF, nơi mỗi dòng đến từ một mô hình duy nhất. Nhưng lúc test, chúng lại được áp lên xác suất đã trung bình của 4 mô hình fold. Phép trung bình làm xác suất "mềm" hơn: tỷ lệ |logit| test/OOF khoảng 0,94 (transformer 0,89–0,98). Ngoài ra, bias B fit lại trong diễn tập là [0,0; 0,6; 0,4], khác bias trong recipe là [0,0; 0,2; 0,5].

Nguồn: `ROADMAP.md` mục 6.1; `outputs/p82_rehearsal/report.json` (`system_fresh_oof.B.bias_refit`); `outputs/submissions/recipe.json` (`B.bias`).

**Bản sửa v2.** Stacker và bias được áp cho **từng mô hình fold trước, rồi mới lấy trung bình** (`apply_mode = per_fold`). Ở chế độ diễn tập, report chấm thêm các biến thể: cách cũ (`mean_then_*`), trung bình đều (`mean_components`) và không bias (`ensemble_no_bias`). Kiểm thử: 46/46 test đạt, SMOKE trên máy đạt. Bundle mới: `kaggle/sqe_p82_v2_bundle.zip` (ở thư mục cha).

Nguồn: `ROADMAP.md` mục 6.1; `HANDOFF_CS221.md` mục 0c.

### 7.3. Diễn tập 2 và quy tắc quyết định (đặt trước khi có kết quả)

Quy tắc dưới đây được đặt ngày 27/10/2026, **trước** khi chạy diễn tập 2:

- **A:** giữ stacking nếu điểm held-out của stacking (áp theo fold) ≥ `mean_components` − 0,01. Nếu không, đổi A sang **trung bình đều 10 thành phần** (không có tham số học; OOF 5 fold đạt 0,7536).
- **B:** giữ bias nếu điểm held-out khi có bias (áp theo fold) ≥ `ensemble_no_bias` − 0,01. Nếu không, bỏ bias (OOF 5 fold: không bias 0,6145, có bias 0,6159).
- Dùng dung sai −0,01 vì một fold có nhiễu khoảng ±0,02, và bằng chứng OOF 5 fold nghiêng nhẹ về phương án có tham số.
- Sau quyết định này, **đóng băng recipe**.

Nguồn: `ROADMAP.md` mục 6.1 ("Quy tắc quyết định cho diễn tập 2").

**Kết quả diễn tập 2** (04/12/2026; Tesla T4, 158,3 phút; train fold 1–4 bằng CV 4 fold, test = fold 0 giấu nhãn, 599 mẫu):

| Biến thể trên fold 0 held-out | A macro-F1 | B macro-F1 |
|---|---:|---:|
| **Hệ thống nộp v2 (áp theo fold)** | **0,7474** | **0,6317** |
| Cách cũ (`mean_then_*`, trung bình rồi mới áp) | 0,7474 | 0,6365 |
| Trung bình đều (`mean_components`) | 0,7545 | 0,6402 |
| Không bias (`ensemble_no_bias`) | — | 0,6402 |
| OOF recipe cùng fold 0 (mốc) | 0,7523 | 0,6322 |
| Phân bố nhãn dự đoán | yes 50,9% / no 49,1% | no 41,2% / explicit 31,6% / implicit 27,2% |

F1 từng lớp của hệ thống nộp: A no 0,7592, yes 0,7356; B no 0,7486, implicit 0,4969, explicit 0,6496.
Nguồn: `outputs/p82_rehearsal_v2/report.json`; mốc OOF do `kaggle/import_p82_rehearsal.py` tính từ `outputs/selection/selected_*.csv`.

So với diễn tập 1 (cách cũ): A 0,7458 → 0,7474, B 0,6365 → 0,6317. Hai lượt train lại khác nhau (seed/GPU, transformers 5.16.1 → 5.20.2), nên chênh lệch nhỏ cỡ này nằm trong nhiễu. Nguồn diễn tập 1: `outputs/p82_rehearsal/report.json`, `ROADMAP.md` mục 6.1.

**Quyết định A:** chênh −0,0071 so với `mean_components` (ngưỡng −0,01) → **giữ stacking**.

**Quyết định B:** chênh −0,0085 so với `ensemble_no_bias` (ngưỡng −0,01) → **giữ bias**.

**Recipe đóng băng (04/12/2026):** A = stacking hồi quy logistic trên 10 thành phần (OOF phát triển 0,7587); B = trung bình top-3 (DeBERTa-v3, 2 model multi-task Twitter-RoBERTa-hate) + bias (OOF phát triển 0,6159). Khối `freeze` trong `outputs/submissions/recipe.json` ghi quy tắc, số liệu và mã băm report; bản trước khi đóng băng ở `outputs/audit/2026-12-04-freeze/before/`. Quyết định do `scripts/p82_decide_freeze.py` áp tự động.

**Nhận xét thận trọng:** trên fold 0 held-out, phương án có tham số học thua phương án trung bình đều ở **cả hai lượt diễn tập** (A: −0,0137 rồi −0,0071; B: −0,0037 rồi −0,0085), dù đều nằm trong dung sai đã đặt trước. Ngược lại, trên OOF 5 fold thì phương án có tham số nhỉnh hơn (A +0,0051; B +0,0014). Bằng chứng một fold (599 mẫu, nhiễu ≈ ±0,02) không đủ để đảo quyết định, nên giữ đúng quy tắc. Cần nêu điểm này như một giới hạn: điểm test có thể thấp hơn điểm OOF phát triển khoảng 0,005–0,015.

### 7.4. Kết quả test chính thức

Kỳ đánh giá của BTC (10–31/01/2027) trùng với hạn môn (23/01/2027), nên điểm test chính thức nhiều khả năng chưa có khi nộp báo cáo môn. Báo cáo môn vì vậy dùng điểm phát triển (OOF 5 fold) và điểm diễn tập. [Tuỳ chọn: nếu đã nộp lên Codabench trước 23/01 và bảng xếp hạng hiển thị điểm thì bổ sung tại đây.]

---

## 8. Giới hạn và hướng phát triển

### 8.1. Giới hạn

1. **Đánh giá:** điểm dùng để chọn hệ thống là cross-fitting tầng quyết định, chưa phải nested CV cho toàn pipeline (mục 3.4). Diễn tập dùng fold 0, vốn đã tham gia phát triển, nên hơi lạc quan.
2. **Chỉ một seed (42):** độ lệch chuẩn giữa các fold (0,010–0,026) cùng cỡ với nhiều mức cải thiện. Chưa tách được một cải thiện 0,005 khỏi nhiễu.
3. **Nhiều phép so sánh:** P3 so 6 chiến lược; P8 thử 4 biến thể stacking qua 2 lượt. Có rủi ro chọn trúng may. Diễn tập 1 đã cho thấy stacking A kém trung bình đều trên held-out.
4. **Lớp implicit:** F1 implicit của recipe B hiện hành (0,4426) còn thấp hơn recipe 18/10 (0,4631). Recipe mới đạt macro-F1 cao hơn nhờ lớp no và explicit.
5. **Ngữ cảnh:** các cách đưa title/description đã thử đều không giúp được, trong khi guideline nhấn mạnh vai trò của ngữ cảnh. Đây là khoảng trống chưa giải quyết.
6. **Qwen:** chỉ được đánh giá trên fold 0, dùng bản lượng tử hoá Q4_K_M, và nhận input khác các mô hình có giám sát. Qwen không có xác suất để kết hợp vào ensemble.
7. **Môi trường:** máy nhà (transformers 5.14.1) và Kaggle (5.16.1) khác phiên bản. Khả năng tái lập phụ thuộc vào phần cứng và phiên bản thư viện.

Nguồn: `ROADMAP.md` mục 6.1, mục 7; `outputs/submissions/recipe.json`.

### 8.2. Hướng phát triển

- **Chạy nhiều seed** để ước lượng nhiễu, trước khi nhận các cải tiến nhỏ.
- **R-Drop / FGM** cho thành phần mạnh nhất (P9, tuỳ chọn). Mức lợi kỳ vọng nhỏ, cần so cặp.
- **Gated late-fusion cho ngữ cảnh** (P10): tách tín hiệu của comment khỏi phần ngữ cảnh dùng chung theo video.
- **Dùng Qwen sinh lời giải thích** rồi dùng chúng để fine-tune (P10). Cách này tốn nhiều giờ GPU, hiệu quả chưa chắc chắn.
- **Đánh giá chặt hơn:** dùng outer split để có nested CV cho toàn pipeline.

Nguồn: `ROADMAP.md` mục 6.1 (bảng đánh giá và kế hoạch theo mốc).

---

## 9. Tái lập

### 9.1. Môi trường

| Nơi chạy | Cấu hình |
|---|---|
| Kaggle (train P4, P7, diễn tập 1) | Tesla T4; Python 3.13.15; PyTorch 2.11.0+cu128; Transformers 5.16.1 (Wolf et al., 2020); scikit-learn 1.6.1; CUDA 12.8 |
| Kaggle (diễn tập 2, 04/12/2026) | Tesla T4; Python 3.13.16; PyTorch 2.11.0+cu130; Transformers 5.20.2 (nguồn: `outputs/p82_rehearsal_v2/kaggle_env.json`) |
| Máy nhà (CPU: P3, P8, kiểm thử; GPU: chẩn đoán P7) | Kernel `Python (sqe-gpu)` = `C:\Users\ADMIN\venvs\sqe`; Python 3.14.4; torch 2.11 cu128; transformers 5.14.1; GPU RTX A2000 |
| Qwen (notebook 06) | Ollama 0.40.3; `qwen2.5:7b-instruct-q4_K_M`; num_ctx 4096; Python 3.13.15 |

Nguồn: `outputs/audit/2026-10-20-p4-results/P4_REVIEW.md` mục 2; `ROADMAP.md` mục 6.1 ("Môi trường chuẩn"); `outputs/p82_rehearsal/kaggle_env.json`; `outputs/llm_cache/environment.json`; `WORKLOG_CS221.md` mục 26/10 (khuya, tiếp).

Các bước chạy nặng (train, diễn tập) thực hiện trên GPU T4 của Kaggle. Phần chọn hệ thống (P3, P8) chỉ cần CPU. Không cài hoặc hạ cấp thư viện bằng `%pip` trong notebook.

### 9.2. Cấu trúc và lệnh chính

- Split chuẩn: `data/splits/folds_en.csv` (2.989 mẫu, 243 video).
- Notebook thí nghiệm 01–08 ở `notebooks/Baseline/`; notebook P7/P8 ở `notebooks/`.
- Chọn hệ thống (CPU, không train): chạy `C:/Python314/python.exe -X utf8 scripts/run_p3_selection.py` từ thư mục `SemEval2027_Task8/`.
- Suy luận test: `scripts/predict_test.py --test <tsv>`. Diễn tập có chấm điểm: `--pseudo-test-fold K`. Chạy thử: `--smoke`.
- Diễn tập trên Kaggle: xem `kaggle/HUONG_DAN_KAGGLE_P82.md` (thư mục cha, mục v2).
- Recipe kèm hash nguồn, thứ tự nhãn và cấu hình thành phần: `outputs/submissions/recipe.json`.
- Kiểm tra artifact: `scripts/audit_artifacts.py`.

Nguồn: `ROADMAP.md` mục 6.1, mục 8; `HANDOFF_CS221.md` mục 0, 5.

### 9.3. Kiểm thử

Bộ kiểm thử `tests/` có **46 test, đều đạt** sau bản sửa v2 (27/10/2026). Các nhóm kiểm thử gồm: kiểm tra OOF, ensemble từ chối NaN, chọn hệ thống không rò rỉ fold đang chấm, lưu/nạp checkpoint, và quy trình test-time.

Nguồn: `HANDOFF_CS221.md` mục 0c; `WORKLOG_CS221.md` các mục 18/10 và 26/10–27/10.

### 9.4. Định dạng nộp

Mỗi subtask nộp một file. Mỗi dòng gồm `StereoQueerEval_id` và nhãn, ngăn cách bằng tab. File không chứa văn bản gốc và phải giữ nguyên ID cùng thứ tự. Nhãn A: `yes` / `no`. Nhãn B: `yes_explicit` / `yes_implicit` / `no`.

Nguồn: `docs/Guidelines_for_Participants_v1.pdf` mục 5; `ROADMAP.md` mục 6.1 ("lần 3").

[CẦN BỔ SUNG: quy cách header, tên file và giới hạn số lượt nộp trên Codabench, khi BTC công bố.]

---

## Tài liệu tham khảo

Antypas, D., & Camacho-Collados, J. (2023). Robust hate speech detection in social media: A cross-dataset empirical evaluation. In *Proceedings of the 7th Workshop on Online Abuse and Harms (WOAH)* (pp. 231–242). Association for Computational Linguistics. https://aclanthology.org/2023.woah-1.25

He, P., Gao, J., & Chen, W. (2023). DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing. In *The Eleventh International Conference on Learning Representations (ICLR 2023)*. https://arxiv.org/abs/2111.09543

Liu, Y., Ott, M., Goyal, N., Du, J., Joshi, M., Chen, D., Levy, O., Lewis, M., Zettlemoyer, L., & Stoyanov, V. (2019). RoBERTa: A robustly optimized BERT pretraining approach. *arXiv preprint arXiv:1907.11692*. https://arxiv.org/abs/1907.11692

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Qwen Team: Yang, A., Yang, B., Zhang, B., Hui, B., Zheng, B., Yu, B., Li, C., et al. (2024). Qwen2.5 technical report. *arXiv preprint arXiv:2412.15115*. https://arxiv.org/abs/2412.15115

StereoQueerEval Organizers. (2026). *StereoQueerEval – Guidelines for participants* (Version 1, 18/09/2026). SemEval-2027 Task 8. https://stereoqueereval.github.io/ (bản lưu: `docs/Guidelines_for_Participants_v1.pdf`)

Wolf, T., Debut, L., Sanh, V., Chaumond, J., Delangue, C., Moi, A., Cistac, P., Rault, T., Louf, R., Funtowicz, M., Davison, J., Shleifer, S., von Platen, P., Ma, C., Jernite, Y., Plu, J., Xu, C., Le Scao, T., Gugger, S., Drame, M., Lhoest, Q., & Rush, A. M. (2020). Transformers: State-of-the-art natural language processing. In *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: System Demonstrations* (pp. 38–45). Association for Computational Linguistics.

Wolpert, D. H. (1992). Stacked generalization. *Neural Networks, 5*(2), 241–259.

Phần mềm: Ollama 0.40.3 (https://ollama.com), dùng để chạy `qwen2.5:7b-instruct-q4_K_M` cục bộ.

[CẦN BỔ SUNG: bài tổng quan chính thức của task (task description paper) khi BTC công bố; đổi định dạng trích dẫn theo yêu cầu của môn/hội nghị nếu khác APA.]
