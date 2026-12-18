# Kịch bản thuyết trình – Slide_CS221 (không demo)

Sinh tự động bởi `build_slides.py` (cùng nội dung speaker notes trong `Slide_CS221.pptx`). Mọi điểm là điểm phát triển (CV 5 fold theo video) hoặc điểm diễn tập trên fold giấu nhãn, **không phải điểm test chính thức**.

## 1. Canh giờ

| # | Slide | Người nói | Thời lượng | Mốc kết thúc |
|---:|---|---|---:|---:|
| 1 | Bìa | Đào Xuân Minh Trí | 35 giây | 0:35 |
| 2 | Nội dung trình bày | Đào Xuân Minh Trí | 15 giây | 0:50 |
| 3 | Phần 01 – Giới thiệu bài toán | Đào Xuân Minh Trí | 4 giây | 0:54 |
| 4 | Bối cảnh và động lực | Đào Xuân Minh Trí | 45 giây | 1:39 |
| 5 | Phát biểu bài toán | Đào Xuân Minh Trí | 45 giây | 2:24 |
| 6 | Vì sao bài toán khó | Đào Xuân Minh Trí | 50 giây | 3:14 |
| 7 | Phần 02 – Ngữ liệu | Đào Xuân Minh Trí | 4 giây | 3:18 |
| 8 | Ngữ liệu StereoQueerEval (tiếng Anh) | Đào Xuân Minh Trí | 45 giây | 4:03 |
| 9 | Phân tích ngữ liệu thủ công: 65 mẫu | Đào Xuân Minh Trí | 60 giây | 5:03 |
| 10 | EDA: quan hệ A × B và từ vựng phân biệt | Hoàng Minh Triết | 50 giây | 5:53 |
| 11 | Phần 03 – Phương pháp | Hoàng Minh Triết | 4 giây | 5:57 |
| 12 | Thiết lập đánh giá: 5 fold theo video | Hoàng Minh Triết | 55 giây | 6:52 |
| 13 | Tổng quan hệ thống | Hoàng Minh Triết | 45 giây | 7:37 |
| 14 | Các mô hình thành phần | Hoàng Minh Triết | 55 giây | 8:32 |
| 15 | LLM Qwen2.5-7B-Instruct: chỉ để đối chiếu | Hoàng Minh Triết | 45 giây | 9:17 |
| 16 | Kết hợp mô hình: ensemble và stacking | Hoàng Minh Triết | 55 giây | 10:12 |
| 17 | Ví dụ: một bình luận đi qua hệ thống | Phan Minh Trí | 65 giây | 11:17 |
| 18 | Phần 04 – Thực nghiệm và kết quả | Phan Minh Trí | 4 giây | 11:21 |
| 19 | Kết quả (CV 5 fold theo video) | Phan Minh Trí | 50 giây | 12:11 |
| 20 | Ngữ cảnh video: chưa giúp ổn định | Phan Minh Trí | 45 giây | 12:56 |
| 21 | Phân tích lỗi: lớp implicit kẹt ở giữa | Phan Minh Trí | 55 giây | 13:51 |
| 22 | Diễn tập toàn quy trình và nộp Codabench | Phan Minh Trí | 55 giây | 14:46 |
| 23 | Phần 05 – Kết luận | Phan Minh Trí | 4 giây | 14:50 |
| 24 | Kết luận, hạn chế và hướng phát triển | Phan Minh Trí | 45 giây | 15:35 |
| 25 | Cảm ơn – Hỏi & đáp | cả nhóm | 10 giây | 15:45 |

Tổng: **15:45** — Đào Xuân Minh Trí slide 1–9 (5:03); Hoàng Minh Triết slide 10–16 (5:09); Phan Minh Trí slide 17–24 (5:23).
Nếu bị giới hạn 10 phút: bỏ slide 10, 15, 20 (chuyển sang phần hỏi đáp) và nói ngắn slide 14, 16.

Chuyển lượt: cuối slide 9, Đào Xuân Minh Trí nói "Phần tiếp theo xin mời bạn Hoàng Minh Triết"; cuối slide 16, Hoàng Minh Triết nói "Phần tiếp theo xin mời bạn Phan Minh Trí". Slide cuối: cả nhóm cùng trả lời câu hỏi.

## 2. Lời nói theo slide

### Slide 1 – Bìa (Đào Xuân Minh Trí, ~35 giây)

Kính chào thầy và các bạn. Nhóm em gồm Đào Xuân Minh Trí, Hoàng Minh Triết và Phan Minh Trí. Đề tài của nhóm là phát hiện khuôn mẫu và ngôn từ thù ghét nhắm vào cộng đồng LGBTQIA+ trong bình luận YouTube, theo SemEval-2027 Task 8 StereoQueerEval, làm Subtask A và B trên dữ liệu tiếng Anh. Em là Đào Xuân Minh Trí, sẽ trình bày bài toán và ngữ liệu; bạn Hoàng Minh Triết trình bày phương pháp; bạn Phan Minh Trí trình bày thực nghiệm, kết quả và kết luận. Xin lưu ý: một số ví dụ có từ ngữ xúc phạm, nhóm đã che một phần và chỉ trích để phân tích.

*Nguồn số liệu:* Tên nhóm, MSSV, GV, lớp: user cung cấp 18/12/2026

### Slide 2 – Nội dung trình bày (Đào Xuân Minh Trí, ~15 giây)

Bài trình bày gồm năm phần: giới thiệu bài toán, ngữ liệu, phương pháp, thực nghiệm và kết quả, cuối cùng là kết luận.

*Nguồn số liệu:* —

### Slide 3 – Phần 01 – Giới thiệu bài toán (Đào Xuân Minh Trí, ~4 giây)

Chuyển sang phần 1: giới thiệu bài toán (bối cảnh, phát biểu bài toán và thách thức).

*Nguồn số liệu:* —

### Slide 4 – Bối cảnh và động lực (Đào Xuân Minh Trí, ~45 giây)

Bình luận YouTube dưới các video về LGBTQIA+ chứa nhiều khuôn mẫu và lời thù ghét. Khó ở chỗ thù ghét thường không nói thẳng: mỉa mai, ẩn ý, hoặc phải đọc cùng tiêu đề video mới hiểu. Trên tập train tiếng Anh, 70,3% bình luận thù ghét không chứa từ chỉ danh tính như gay hay trans, nên lọc theo từ khoá là không đủ. SemEval-2027 Task 8 StereoQueerEval cung cấp dữ liệu và thước đo chung cho bài toán này, với bốn ngôn ngữ. Nhóm chọn tiếng Anh, làm Subtask A và B. Mục tiêu: xây hệ thống tốt nhất có thể, đánh giá trung thực trên các video chưa thấy, và sẵn sàng nộp Codabench.

*Nguồn số liệu:* 70,3%: eda_summary.json (pct_hateful_without_identity_term_en) qua BAO_CAO_P5_NHAP.md mục 2.4; 2.989/243: mục 2.1; 4 ngôn ngữ EN/IT/NL/FA: KE_HOACH mục 1

### Slide 5 – Phát biểu bài toán (Đào Xuân Minh Trí, ~45 giây)

Mỗi mẫu là bộ ba: tiêu đề video, mô tả video và bình luận; bình luận là đối tượng cần gán nhãn. Subtask A là phân loại nhị phân: bình luận có chứa khuôn mẫu hay không, khuôn mẫu là niềm tin khái quát, đơn giản hoá về một nhóm người. Subtask B có ba lớp: no là không thù ghét; yes_implicit là thù ghét gián tiếp, hàm ý hoặc mã hoá; yes_explicit là thù ghét trực tiếp, có lời miệt thị. Thước đo chính thức là macro-F1, nghĩa là mỗi lớp đóng góp như nhau, lớp hiếm implicit cũng quan trọng như lớp no. Ban tổ chức cho ba baseline: random, majority và Qwen2.5-7B zero-shot.

*Nguồn số liệu:* Định nghĩa nhãn, macro-F1, baseline BTC: BAO_CAO_P5_NHAP.md mục 1.2–1.3 (Guidelines v1)

### Slide 6 – Vì sao bài toán khó (Đào Xuân Minh Trí, ~50 giây)

Có bốn khó khăn chính. Một, lớp implicit trên bề mặt rất giống lớp no: người viết dùng mỉa mai, dùng từ tích cực với nghĩa ngược lại; ở các mô hình transformer đơn, F1 của lớp implicit chỉ khoảng 0,42 đến 0,44. Hai, nhiều bình luận phải đọc cùng tiêu đề video: câu 'Respect to Turkish police' nghe trung tính, nhưng dưới video cảnh sát giải tán diễu hành Pride thì là tán thành đàn áp, nên được gán implicit. Ba, thô tục không đồng nghĩa với thù ghét: chửi những người kỳ thị vẫn là no, phải xác định đúng đối tượng bị công kích. Bốn, nhãn phụ thuộc mạnh vào video: chỉ cần dùng tỉ lệ nhãn của các bình luận khác cùng video đã đạt macro-F1 A 0,615 và B 0,485, nên nếu chia dữ liệu ngẫu nhiên, điểm sẽ cao giả tạo.

*Nguồn số liệu:* F1 implicit 0,42–0,44: BAO_CAO_P5_NHAP.md mục 5.1; ví dụ Turkish police: samples_65.csv #17 (training_EN_2457); homophobes: #9 (training_EN_0547); video-prior 0,615/0,485: mục 3.2

### Slide 7 – Phần 02 – Ngữ liệu (Đào Xuân Minh Trí, ~4 giây)

Chuyển sang phần 2: ngữ liệu (thống kê, phân tích thủ công 65 mẫu và eda).

*Nguồn số liệu:* —

### Slide 8 – Ngữ liệu StereoQueerEval (tiếng Anh) (Đào Xuân Minh Trí, ~45 giây)

Tập train tiếng Anh có 2.989 bình luận thuộc 243 video; trung vị mỗi video có 12 bình luận, mỗi bình luận dài khoảng 24 token. Tập test theo guideline có 743 mẫu, lấy từ các video khác. Về nhãn: Subtask A có 44,4% yes. Subtask B có 47,1% no, còn hai lớp thù ghét gần cân bằng: implicit 25,8% và explicit 27,1%. Dữ liệu không quá lệch, nhưng lớp implicit vừa ít hơn vừa khó hơn, nên dùng macro-F1 là hợp lý.

*Nguồn số liệu:* 2.989 / 243 / 12 / 24 token / 743: BAO_CAO_P5_NHAP.md mục 2.1 (eda_summary.json); phân phối nhãn: mục 2.2; hình outputs/eda/figures/01_label_distribution_en.png

### Slide 9 – Phân tích ngữ liệu thủ công: 65 mẫu (Đào Xuân Minh Trí, ~60 giây)

Nhóm đọc và ghi chú tay 65 mẫu, chọn có chủ đích theo sáu ô kết hợp nhãn A và B. Bốn ví dụ tiêu biểu: ví dụ thứ nhất có từ tục và chữ disgusting, nhưng đối tượng là những người kỳ thị, nội dung bênh vực người đồng tính, nên cả A và B đều là no. Ví dụ thứ hai nhắc lại khuôn mẫu 'song tính không có thật' để chế giễu nó, nên A là yes nhưng B là no. Ví dụ thứ ba chỉ có bốn từ khen cảnh sát, nhưng tiêu đề là cảnh sát giải tán diễu hành Pride, nên là implicit. Ví dụ thứ tư dùng slur trực tiếp, explicit rõ ràng. Tổng hợp: 31 trên 65 mẫu cần ngữ cảnh video mới gán nhãn chắc chắn. Vì chọn có chủ đích nên các tỉ lệ này chỉ mang tính minh hoạ.

*Nguồn số liệu:* samples_65.csv: #9 training_EN_0547, #34 training_EN_0044, #17 training_EN_2457, #59 training_EN_0130; 31/65, 21+44: phan_tich_65_mau.tex mục 'Cách chọn 65 mẫu' và cột nguon

### Slide 10 – EDA: quan hệ A × B và từ vựng phân biệt (Hoàng Minh Triết, ~50 giây)

Hai nhãn liên quan chặt: hệ số Cramér's V giữa A và B là 0,528. Tỉ lệ bình luận có khuôn mẫu tăng dần theo mức thù ghét: 18,5% ở lớp no, 53,9% ở implicit và 80,2% ở explicit. Nghĩa là tín hiệu khuôn mẫu giúp tách thù ghét khỏi không thù ghét, nhưng ít giúp tách implicit khỏi explicit. Biểu đồ bên phải là log-odds của từ: phía explicit có những từ miệt thị như disgusting, abomination; phía implicit lại là các từ rất bình thường như channel, of course, woke. Điều này giải thích vì sao mô hình dựa trên từ vựng khó nhận ra implicit.

*Nguồn số liệu:* Cramér's V 0,528; 18,5/53,9/80,2%: BAO_CAO_P5_NHAP.md mục 2.3; hình 03_AB_crosstab_en.png, 08_logodds_implicit_vs_explicit_en.png

### Slide 11 – Phần 03 – Phương pháp (Hoàng Minh Triết, ~4 giây)

Chuyển sang phần 3: phương pháp (thiết lập đánh giá, mô hình thành phần và kết hợp mô hình).

*Nguồn số liệu:* —

### Slide 12 – Thiết lập đánh giá: 5 fold theo video (Hoàng Minh Triết, ~55 giây)

Vì test lấy từ các video khác, nhóm chia train thành 5 fold theo video: không video nào nằm ở hai fold, và tỉ lệ nhãn giữa các fold lệch không quá 0,0011. Bằng chứng cần chia theo video: với TF-IDF chỉ dùng tiêu đề và mô tả, chia ngẫu nhiên cho A 0,587, còn chia theo video chỉ 0,53; nghĩa là chia ngẫu nhiên làm điểm cao giả tạo. Nhóm báo cáo trung bình và độ lệch chuẩn của 5 fold. Mọi quyết định như chọn mô hình, trọng số, bias hay stacker đều học trên bốn fold rồi chấm trên fold còn lại, và phải qua quy tắc đặt trước: ensemble phải hơn mô hình đơn ít nhất 0,005; stacking phải hơn 0,005 và thắng cả 5 fold. Điểm này là điểm phát triển, không phải điểm test.

*Nguồn số liệu:* Số video/fold 49/51/52/50/41, lệch 0,0011: BAO_CAO_P5_NHAP.md mục 2.5; rò rỉ 0,587/0,53/0,44/0,397: mục 3.2; quy tắc: mục 3.4–3.5, recipe.json selection_rule

### Slide 13 – Tổng quan hệ thống (Hoàng Minh Triết, ~45 giây)

Em xin trình bày phần phương pháp. Đây là toàn bộ pipeline. Dữ liệu được chia 5 fold theo video. Các mô hình thành phần, gồm TF-IDF, RoBERTa với bốn cách đưa ngữ cảnh, Twitter-RoBERTa-hate, mô hình đa nhiệm và DeBERTa-v3, đều được train theo 5 fold để có xác suất ngoài fold, gọi là OOF, và các file này được kiểm tra hợp lệ. Từ xác suất OOF, nhóm chọn cách kết hợp: A dùng stacking trên 10 mô hình, B lấy trung bình ba mô hình rồi cộng bias. Khi có test, mỗi thành phần dùng các mô hình fold, áp stacker hoặc bias cho từng fold rồi lấy trung bình, ghi ra file nộp Codabench. Qwen chỉ dùng để đối chiếu.

*Nguồn số liệu:* Hình report/figures/pipeline.png; OOF 0,7587/0,6159: recipe.json

### Slide 14 – Các mô hình thành phần (Hoàng Minh Triết, ~55 giây)

Bảng này là điểm CV 5 fold của các mô hình đơn, input chỉ là bình luận. TF-IDF kết hợp n-gram từ và ký tự với hồi quy logistic đạt A 0,7002 và B 0,5249. Mọi transformer đều vượt TF-IDF rõ, nhất là ở B. Twitter-RoBERTa-hate được tiền huấn luyện trên tweet và dữ liệu hate. Mô hình đa nhiệm dùng chung encoder cho A và B, tăng B lên 0,6006. DeBERTa-v3 tốt nhất ở cả hai subtask: A 0,7404, B 0,6041. Một bài học kỹ thuật: lần đầu DeBERTa cho loss NaN từ epoch đầu; nguyên nhân là checkpoint lưu ở fp16 và bị train thẳng trên trọng số fp16. Nạp lại ở fp32 và thêm chuẩn hoá NFKC thì loss hữu hạn, giảm đều ở cả 10 lượt chạy.

*Nguồn số liệu:* Toàn bộ điểm: outputs/results/validated_results.csv (BAO_CAO_P5_NHAP.md mục 5.1); lỗi NaN DeBERTa: mục 4.6

### Slide 15 – LLM Qwen2.5-7B-Instruct: chỉ để đối chiếu (Hoàng Minh Triết, ~45 giây)

Nhóm thử Qwen2.5-7B-Instruct, lượng tử hoá Q4, chạy cục bộ qua Ollama với temperature 0, theo hai kiểu zero-shot và few-shot, chỉ chấm trên fold 0 gồm 599 mẫu. Few-shot cải thiện rõ: B tăng từ 0,4612 lên 0,5187, F1 implicit tăng từ 0,1611 lên 0,3402. Nhưng Qwen few-shot vẫn thấp hơn cả TF-IDF trên cùng fold, và chỉ trả về nhãn chứ không có xác suất nên không đưa vào ensemble được. Vì vậy Qwen chỉ là thí nghiệm đối chiếu. Lưu ý so sánh không cùng điều kiện: Qwen được đọc cả tiêu đề, mô tả và bình luận, còn các mô hình khác chỉ đọc bình luận.

*Nguồn số liệu:* outputs/results/llm_comparison_fold0.csv (BAO_CAO_P5_NHAP.md mục 5.7); cấu hình Qwen: mục 4.7

### Slide 16 – Kết hợp mô hình: ensemble và stacking (Hoàng Minh Triết, ~55 giây)

Từ xác suất OOF, nhóm thử sáu chiến lược ensemble và bốn biến thể stacking, tất cả chọn bằng cross-fit. Với A, phương án ensemble tốt nhất là greedy cộng bias, 0,7460. Stacking dùng logit của 10 mô hình làm đặc trưng, chuẩn hoá rồi cho vào hồi quy logistic, đạt 0,7587, hơn 0,0127 và thắng cả 5 fold, nên được nhận theo quy tắc chặt. Với B, trung bình ba mô hình DeBERTa-v3 và hai mô hình đa nhiệm, sau đó cộng một vector bias vào log-xác suất từng lớp, đạt 0,6159, thắng mô hình đơn ở cả 5 fold. Lưu ý: mô hình đơn ở đây được chọn trên bốn fold rồi chấm fold còn lại, nên điểm 0,5897 thấp hơn điểm DeBERTa 0,6041 ở slide trước. Stacking cho B có điểm trung bình cao hơn, 0,6252, nhưng chỉ thắng 3/5 fold nên không nhận. Ý tưởng dùng xác suất A để hỗ trợ B cũng bị bác: 0,6172, thắng 2/5.

*Nguồn số liệu:* outputs/results/p3_strategies.csv; outputs/p8_stacking/p8_results.csv; recipe.json (B.bias = [0; 0,2; 0,5]) — BAO_CAO_P5_NHAP.md mục 5.4–5.6

### Slide 17 – Ví dụ: một bình luận đi qua hệ thống (Phan Minh Trí, ~65 giây)

Thay cho demo, nhóm minh hoạ một bình luận thật trong tập train, mã training_EN_2987, dưới video về một cầu thủ bóng đá chuyển giới người Argentina: 'Yeah.. super fair to all those REAL women.' Nhãn gốc: A yes, B implicit, vì đây là mỉa mai và ngầm phủ nhận bản dạng giới. Đây là xác suất OOF thật, tức mỗi mô hình dự đoán bình luận này khi chưa từng thấy fold 3 chứa nó. Ở A, các mô hình bất đồng mạnh: DeBERTa 0,99, nhưng Twitter-RoBERTa-hate chỉ 0,02. Stacker học trên bốn fold còn lại cho 0,78, nên đoán yes, đúng. Ở B, ba mô hình đều nghiêng về implicit nhưng mô hình đa nhiệm gần như chia đôi; trung bình cho implicit 0,58, cộng bias học trên bốn fold kia vẫn giữ implicit, đúng. Nhóm đã tái tạo các con số này từ code và khớp file OOF của hệ thống. Với bias cuối của recipe là 0; 0,2; 0,5, kết quả vẫn là implicit.

*Nguồn số liệu:* outputs/oof/*_A.csv, *_B.csv (dòng training_EN_2987); stacker tái tạo bằng src/sqe/stacking.py khớp selected_A.csv; bias fold 3 = [0.0, 0.1, 0.7] từ selection/fold_decisions.json khớp selected_B.csv; samples_65.csv #47

### Slide 18 – Phần 04 – Thực nghiệm và kết quả (Phan Minh Trí, ~4 giây)

Chuyển sang phần 4: thực nghiệm và kết quả (kết quả, ngữ cảnh video, phân tích lỗi và diễn tập).

*Nguồn số liệu:* —

### Slide 19 – Kết quả (CV 5 fold theo video) (Phan Minh Trí, ~50 giây)

Biểu đồ tổng hợp macro-F1 của các hệ thống, thanh lỗi là độ lệch chuẩn giữa 5 fold. Từ majority đến TF-IDF rồi đến các transformer, điểm tăng đều, và hệ thống cuối, màu cam, cao nhất ở cả hai subtask: A 0,7587 với stacking 10 mô hình, B 0,6159 với trung bình ba mô hình cộng bias. So với DeBERTa đơn, hệ thống cuối tăng khoảng 0,018 ở A và 0,012 ở B. Lớp implicit vẫn là điểm yếu: F1 chỉ 0,4426. Xin nhấn mạnh đây là điểm phát triển trên tập train, không phải điểm test chính thức.

*Nguồn số liệu:* validated_results.csv (các dòng cv5_video và selected_recipe); chênh so với DeBERTa (+0,018 / +0,012) tính từ cùng file; F1 implicit 0,4426: p3_strategies.csv / recipe B — BAO_CAO_P5_NHAP.md mục 5.1, 5.6

### Slide 20 – Ngữ cảnh video: chưa giúp ổn định (Phan Minh Trí, ~45 giây)

Guideline nhấn mạnh ngữ cảnh video, nên nhóm thử bốn cách đưa vào RoBERTa: chỉ bình luận, cặp bình luận và tiêu đề, cặp bình luận với tiêu đề và mô tả, và ghép thẳng cả ba. Kết quả: không cách nào cải thiện ổn định. Ở A, C2 chỉ tăng 0,0014 và thắng 3/5 fold; ở B, mọi cách đều giảm, ghép thẳng giảm tới 0,035. Cắt cụt không giải thích được, vì C2 cắt bình luận ít hơn C0 mà vẫn giảm. Giả thuyết của nhóm: tiêu đề và mô tả dùng chung theo video, nên mô hình học tương quan riêng của từng video và không tổng quát sang video mới. Giả thuyết này chưa được kiểm chứng, và kết luận chỉ áp dụng cho các cách đã thử.

*Nguồn số liệu:* validated_results.csv (roberta-base comment/pair_title/pair_title_desc/concat_tdc); cắt cụt 2,7%/4,5%, 3/5 fold: BAO_CAO_P5_NHAP.md mục 4.5, 5.2; hình context_ablation.png

### Slide 21 – Phân tích lỗi: lớp implicit kẹt ở giữa (Phan Minh Trí, ~55 giây)

Ma trận nhầm lẫn của hệ thống B trên toàn bộ OOF cho thấy lớp implicit chỉ đúng 320 trên 772 mẫu; số bị đoán thành no, 228, và thành explicit, 224, gần bằng nhau. Implicit kẹt ở giữa hai phía. Hai ví dụ: 'impeach' chỉ có một từ, đặt cạnh tiêu đề về ông Trump và lệnh cấm vận động viên chuyển giới thì đây là phản đối chính trị, nhãn no, nhưng hệ thống đoán explicit. Ví dụ thứ hai bề mặt tích cực, có emoji mỉm cười và lời cảm ơn, nhưng thật ra châm biếm rằng câu chuyện ủng hộ Pride đáng ghê tởm, nhãn implicit, hệ thống đoán no. Từ 30 mẫu phân tích lỗi, nhóm rút ra bốn nhóm nguyên nhân: ranh giới implicit, lệch đích công kích, thiếu ngữ cảnh, và mỉa mai hoặc trích dẫn.

*Nguồn số liệu:* Ma trận: selection/selected_B.csv = confusion_best.png (BAO_CAO_P5_NHAP.md mục 6.2); ví dụ: samples_65.csv #1 training_EN_1250, #18 training_EN_2751, dự đoán từ selected_B.csv; 4 nhóm: mục 6.5

### Slide 22 – Diễn tập toàn quy trình và nộp Codabench (Phan Minh Trí, ~55 giây)

Trước khi có test, nhóm diễn tập toàn bộ quy trình suy luận: giấu nhãn fold 0, train lại 11 mô hình trên bốn fold còn lại trên Kaggle T4, mất 158,3 phút. Hệ thống đạt A 0,7474 và B 0,6317, sát mốc OOF trên cùng fold. Lần diễn tập đầu còn giúp phát hiện một lỗi lệch phân phối: stacker học trên xác suất của một mô hình nhưng lại áp lên xác suất đã trung bình; nhóm sửa bằng cách áp cho từng mô hình fold rồi mới trung bình. Quy tắc đặt trước: giữ phương án có tham số nếu không thua phương án trung bình đều quá 0,01. A thua 0,0071, B thua 0,0085, đều trong ngưỡng, nên giữ và đóng băng recipe ngày 04/12/2026. Test phát hành 10/01/2027, kỳ đánh giá kết thúc 31/01/2027.

*Nguồn số liệu:* outputs/p82_rehearsal_v2/report.json (pseudo_test_scores, pseudo_test_variants, minutes_total); recipe.json freeze; mốc OOF 0,7523/0,6322: BAO_CAO_P5_NHAP.md mục 7.3; lịch: KE_HOACH mục 1

### Slide 23 – Phần 05 – Kết luận (Phan Minh Trí, ~4 giây)

Chuyển sang phần 5: kết luận (kết quả đạt được, hạn chế và hướng phát triển).

*Nguồn số liệu:* —

### Slide 24 – Kết luận, hạn chế và hướng phát triển (Phan Minh Trí, ~45 giây)

Tóm lại, nhóm đã xây dựng quy trình đánh giá chia theo video với quy tắc quyết định đặt trước; hệ thống cuối đạt macro-F1 phát triển A 0,7587 và B 0,6159; quy trình suy luận đã được diễn tập trọn vẹn và recipe đã đóng băng. Hạn chế: lớp implicit vẫn thấp, khoảng 0,44; chưa khai thác được ngữ cảnh video; chỉ dùng một seed và chưa có nested CV, nên điểm test có thể thấp hơn điểm CV khoảng 0,005 đến 0,015. Hướng phát triển: chạy nhiều seed để ước lượng nhiễu, thử late-fusion có cổng cho ngữ cảnh, đánh giá bằng nested CV và dùng LLM sinh lời giải thích. Phần tiếp theo là hỏi đáp.

*Nguồn số liệu:* BAO_CAO_P5_NHAP.md mục 5.6, 7.3 (0,005–0,015), 8.1–8.2

### Slide 25 – Cảm ơn – Hỏi & đáp (cả nhóm, ~10 giây)

Nhóm em xin cảm ơn thầy và các bạn đã lắng nghe, rất mong nhận được câu hỏi và góp ý.

*Nguồn số liệu:* —

## 3. Câu hỏi phản biện và gợi ý trả lời

**1. Vì sao chia fold theo video mà không chia ngẫu nhiên?**

Test lấy từ video khác train. Bình luận cùng video chung tiêu đề/mô tả nên chia ngẫu nhiên cho điểm cao giả tạo: TF-IDF chỉ dùng title + desc đạt A 0,587 khi chia ngẫu nhiên so với 0,53 khi chia theo video (B 0,44 so với 0,397). Chỉ dùng tỉ lệ nhãn cùng video đã đạt A 0,615 / B 0,485.

**2. Điểm CV có bị lạc quan không?**

Có thể hơi lạc quan. Cross-fit chỉ áp ở tầng quyết định (chọn mô hình, trọng số, bias, stacker); mô hình nền và chiến lược cuối vẫn chọn trên chính các fold này, chưa phải nested CV. Vì vậy nhóm gọi là điểm phát triển, có diễn tập trên fold giấu nhãn, và dự kiến điểm test có thể thấp hơn khoảng 0,005–0,015.

**3. Guideline nhấn mạnh ngữ cảnh, vì sao thêm title/description lại không giúp?**

Ba cách đưa ngữ cảnh vào RoBERTa đều làm giảm B (−0,0048; −0,0164; −0,0350). Không do cắt cụt (C2 cắt ít hơn C0). Giả thuyết: title/desc dùng chung theo video nên mô hình học tương quan riêng của video, không tổng quát sang video mới. Chưa kiểm chứng; hướng tiếp là late-fusion có cổng. Kết luận chỉ áp dụng cho các cách đã thử.

**4. Vì sao không dùng LLM (Qwen) làm hệ thống chính?**

Trên fold 0, Qwen few-shot đạt A 0,6927 / B 0,5187, thấp hơn cả TF-IDF (0,7056 / 0,5245) và mô hình đa nhiệm (0,7431 / 0,6111). Qwen chỉ trả nhãn, không có xác suất nên không kết hợp được trong ensemble. Lưu ý so sánh khác điều kiện input và chỉ trên 599 mẫu.

**5. Lớp implicit thấp nhất – nhóm đã thử gì, còn hướng nào?**

Đã thử multi-task A+B, class weight, bias theo lớp, stacking B và stacking dùng xác suất A cho B; không cách nào cải thiện ổn định (stack_B+A chỉ thắng 2/5 fold). Implicit lẫn đều với no (228) và explicit (224). Hướng tiếp: nhiều seed, late-fusion ngữ cảnh, dùng LLM sinh lời giải thích để fine-tune.

**6. Trên diễn tập, stacking thua trung bình đều, sao vẫn giữ?**

Quy tắc đặt trước ngày 27/10 (trước khi có kết quả): giữ nếu không thua quá 0,01, vì một fold 599 mẫu có nhiễu khoảng ±0,02 và trên OOF 5 fold phương án có tham số nhỉnh hơn (A +0,0051; B +0,0014). Kết quả A −0,0071, B −0,0085 nằm trong ngưỡng nên giữ; nhóm ghi nhận điểm này là một hạn chế.

**7. 65 mẫu phân tích tay được chọn thế nào, có đại diện không?**

Chọn có chủ đích theo 6 ô A×B: 21 mẫu từ phân tích lỗi + 44 mẫu mới, ưu tiên mẫu minh hoạ hiện tượng (mỉa mai, slur, cần ngữ cảnh...). Không đại diện thống kê; tỉ lệ trong 65 mẫu chỉ mang tính minh hoạ.

**8. Phân công công việc giữa hai thành viên?**

[CẦN BỔ SUNG: bảng phân công thực tế và % đóng góp]. Phân chia thuyết trình: Triết slide 1–8, 16, 18; Trí slide 9–15, 17.

## 4. Ghi chú trước khi thuyết trình

- Điền các chỗ `[CẦN BỔ SUNG]`: trạng thái nộp test (slide 17), phân công (câu hỏi 8).
- Nếu đã có điểm Codabench trước buổi thuyết trình: thêm vào slide 17 và ghi rõ là điểm test chính thức.
- Slide 6, 13, 16 có trích bình luận xúc phạm (đã che một phần); nhắc lưu ý đạo đức ở slide 1.
- Chạy lại: `C:/Python314/python.exe -X utf8 report/slides/build_slides.py` rồi `powershell -File report/slides/export_pdf.ps1`.
