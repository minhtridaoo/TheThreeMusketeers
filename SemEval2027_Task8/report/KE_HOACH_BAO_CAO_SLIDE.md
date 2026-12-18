# Kế hoạch hoàn thiện báo cáo + slide CS221 (không làm demo)

Lập ngày **18/12/2026**. Nhóm: Đào Xuân Minh Trí (24521826), Hoàng Minh Triết (24521847), Phan Minh Trí (24521843).
Đầu vào: nháp `report/BAO_CAO_P5_NHAP.md` (748 dòng, nội dung kỹ thuật xong) + 2 đồ án tham khảo kì trước
(`D:\MINHTRIHOCCODE\HOCKI5\CS221\kham khảo đồ án kì trước\`).

---

## 1. Lịch SemEval-2027 Task 8 (đã kiểm tra lại 18/12/2026, nguồn chính thức)

| Mốc | Ngày | Ghi chú |
|---|---|---|
| Training data | 18/09/2026 | đã có |
| Codabench mở | 27/10/2026 | trễ do lỗi server |
| **Test data EN/IT/NL/FA + bắt đầu đánh giá** | **10/01/2027** | A và B dùng chung cửa sổ |
| **Kết thúc đánh giá (hạn nộp kết quả cuối)** | **31/01/2027** | BTC SemEval cho phép task kết thúc sớm hơn → theo dõi Google Group |
| System paper | 02/2027 (chưa có ngày cụ thể) | trang task yêu cầu nộp "technical report" mô tả hệ thống |
| Thông báo / camera-ready | 03/2027 / 04/2027 | |
| Workshop | 08/2027, ACL 2027, Kyoto | |

Nguồn: [Important dates của task](https://stereoqueereval.github.io/important_dates),
[SemEval-2027](https://semeval.github.io/SemEval2027/), [How to participate](https://stereoqueereval.github.io/how_to_participate).
Trang web **không ghi** link Codabench, số lượt nộp hay định dạng file → phải xem trực tiếp trên Codabench/Google Group (việc B1 trong HANDOFF).

**Va chạm lịch:** hạn báo cáo môn **23/01/2027** nằm *giữa* cửa sổ thi. Leaderboard nhiều khả năng ẩn đến sau 31/01
→ báo cáo môn dùng điểm CV + diễn tập; mục 7.4 (điểm test) để "chưa công bố" là chấp nhận được.

---

## 2. Rút ra từ đồ án kì trước (cùng môn CS221.Q21, GV TS. Nguyễn Trọng Chỉnh)

| | Nhóm Duy Ngô (spam review) | Nhóm Hoàng Anh (POS HMM/CRF) |
|---|---|---|
| Báo cáo | LaTeX, 42 trang | Word, 83 trang |
| File phụ | **Phân tích tay 65 mẫu ngữ liệu** (8 tr.) | **Phân tích ngữ liệu thủ công 65 câu** (46 tr.) |
| Demo | không | Gradio (chỉ minh hoạ) |
| Cuối báo cáo | Kết luận + hạn chế + tham khảo | + **bảng phân công** (nhiệm vụ, % đóng góp, ai thuyết trình slide nào) |

**Điểm cần học theo:**
1. **File "phân tích ngữ liệu thủ công 65 mẫu" — cả hai nhóm đều có ⇒ nhiều khả năng là yêu cầu của môn.**
   Nhóm mình hiện chỉ có 30 mẫu lỗi B (`outputs/error_analysis/sample_30_B.csv`). → **Thiếu, cần làm** (mục 4, bước 2).
2. Bố cục chương giống nhau: Bối cảnh → Mục tiêu → **Ngữ liệu (thống kê + phân tích tay + EDA)** → Phát biểu bài toán
   (input/output, khó khăn) → Tiền xử lý → Phương pháp → Độ đo → Kết quả → Phân tích lỗi → Kết luận/hạn chế.
3. Có **ví dụ minh hoạ end-to-end** (một câu đi qua từng bước pipeline của từng mô hình) — thay thế tốt cho demo.
4. Trang bìa UIT (ĐHQG-HCM / Trường ĐH CNTT / Khoa KHMT), lời cảm ơn, mục lục, danh mục hình/bảng.
5. Bảng phân công có chia slide cho từng người thuyết trình.

Không demo: nhóm Hoàng Anh tự ghi demo "chỉ mang tính minh hoạ", nhóm Duy Ngô không có demo → bỏ demo là an toàn.
Thay demo bằng: slide "một bình luận đi qua pipeline" + slide ví dụ lỗi.

---

## 3. Ánh xạ nháp P5 → bố cục báo cáo nộp

| Chương bản nộp | Lấy từ nháp P5 | Cần thêm |
|---|---|---|
| Bìa, lời cảm ơn, mục lục, DM hình/bảng | — | viết mới (bìa theo mẫu UIT) |
| Tóm tắt (Việt + Anh) | Tóm tắt | rút gọn còn ~200 từ |
| 1. Giới thiệu: bối cảnh, lý do chọn đề tài, mục tiêu | 1.1, 1.4 | tách "Mục tiêu tổng quát / cụ thể" |
| 2. Phát biểu bài toán: Subtask A, B, input/output, khó khăn | 1.2, 1.3 | bảng input→output, mục "đặc điểm gây khó" (implicit vs no, mỉa mai, ngữ cảnh video) |
| 3. Ngữ liệu: nguồn, thống kê, **phân tích tay 65 mẫu**, EDA, chia fold | 2.1–2.5 | tóm tắt file 65 mẫu + 8 hình EDA (`outputs/eda/figures/`) |
| 4. Tiền xử lý | rải rác ở 4.x (NFKC, cắt cụt) | gom thành chương ngắn |
| 5. Phương pháp | 4.1–4.10 | **ví dụ end-to-end** 1 bình luận qua TF-IDF / RoBERTa / stacking; hình `pipeline.pdf` |
| 6. Thiết lập & độ đo | 3.1–3.5 | công thức macro-F1 |
| 7. Kết quả | 5.1–5.7, 7.1–7.3 | biểu đồ so sánh F1 các mô hình (vẽ từ `summary_table.csv`) |
| 8. Phân tích lỗi | 6.1–6.5 | confusion matrix B; quyết định che từ xúc phạm |
| 9. Kết luận, hạn chế, hướng phát triển | 8.1–8.2 | "bài học rút ra" |
| Tài liệu tham khảo | có (APA) | thêm task paper nếu BTC công bố |
| Phụ lục: tái lập, định dạng nộp, **bảng phân công** | 9.1–9.4 | bảng phân công 2 người |

Mục "Trạng thái bản nháp" và các tên mốc nội bộ (P3, P8.2b…) → bỏ khỏi bản nộp hoặc đổi thành tên mô tả.

---

## 4. Kế hoạch theo tuần

| # | Thời gian | Việc | Ra gì | Ai |
|---|---|---|---|---|
| 1 | 18–22/12 | Hỏi GV/lớp: quy cách (Word hay LaTeX, độ dài, mẫu bìa, **có bắt buộc file 65 mẫu không**, thời lượng thuyết trình, ngày thuyết trình). User đọc lại toàn bộ nháp (A1), ghi chỗ cần sửa | điền 5 chỗ `[CẦN BỔ SUNG]` | cả nhóm |
| 2 | 20–28/12 | **Phân tích ngữ liệu thủ công 65 mẫu**: chọn có chủ đích theo 6 ô A×B (no/yes × no/implicit/explicit), mỗi mẫu: comment, title video, nhãn A/B, hiện tượng (khuôn mẫu, mỉa mai, từ lóng, slur, cần ngữ cảnh video), độ khó, nhận xét. Tái dùng 30 mẫu đã ghi chú | `report/PHAN_TICH_65_MAU.(tex/docx)` | Claude soạn khung + chọn mẫu; user viết/duyệt nhận xét |
| 3 | 26/12–03/01 | Tái cấu trúc nháp theo mục 3; viết phần mới (bìa, mục tiêu, khó khăn, ví dụ end-to-end, biểu đồ kết quả, phân công) | nháp v2 | Claude + user duyệt |
| 4 | 03–08/01 | Chuyển định dạng (LaTeX `xelatex` — máy có TeX Live 2026 — hoặc Word nếu GV yêu cầu), chèn hình, đánh số bảng/hình, kiểm số liệu lần cuối | `BaoCao_CS221.pdf` bản 1 | Claude |
| 5 | **trước 10/01** | B1: mở Codabench A/B, đọc starting kit (nhãn B, header, zip, số lượt nộp), nộp thử nếu được | sửa `submission.py` nếu cần | user mở trang, Claude sửa |
| — | **09/01** | **Chốt báo cáo** (chỉ còn sửa nhỏ + mục 7.4) | | |
| 6 | **10–12/01** | Tải test EN → Kaggle T4 bundle v2 (~3 giờ) → Claude kiểm `A.tsv`/`B.tsv` → **nộp sớm** (đừng đợi 31/01) | lượt nộp chính thức | user chạy, Claude kiểm |
| 7 | 08–16/01 | Làm slide (mục 5), song song chờ test | `Slide_CS221.pptx`/`.pdf` | Claude dựng, user chỉnh |
| 8 | 16–20/01 | Tập thuyết trình 2 lượt, canh giờ, chuẩn bị câu hỏi phản biện (mục 6) | kịch bản nói | cả nhóm |
| 9 | 21–22/01 | Đồng bộ số liệu báo cáo ↔ slide; thêm điểm Codabench nếu đã có | bản cuối | |
| — | **23/01** | **Nộp báo cáo + file 65 mẫu + slide** | | |
| 10 | 02/2027 | System paper tiếng Anh (dùng lại báo cáo, theo template ACL) | | |

---

## 5. Dàn ý slide (~18 slide ≈ 15 phút; chỉnh khi biết thời lượng)

| # | Slide | Nội dung / hình | Người nói |
|---|---|---|---|
| 1 | Bìa | tên đề tài, nhóm, GV, lớp | Triết |
| 2 | Bối cảnh & động lực | thù ghét LGBTQIA+ trên YouTube; SemEval-2027 Task 8 | Triết |
| 3 | Bài toán | A: stereotype yes/no; B: no / implicit / explicit; input = comment (+title, desc) | Triết |
| 4 | Thách thức | implicit ≈ no về bề mặt, mỉa mai, cần ngữ cảnh video, mất cân bằng | Triết |
| 5 | Ngữ liệu | 2.989 mẫu EN / 243 video; hình phân phối nhãn | Triết |
| 6 | Phân tích tay 65 mẫu | 3–4 ví dụ tiêu biểu theo ô A×B (che từ xúc phạm) | Triết |
| 7 | EDA chính | quan hệ A×B (crosstab), log-odds implicit vs explicit | Triết |
| 8 | Thiết lập đánh giá | 5 fold theo video (vì sao), macro-F1, quy tắc chấp nhận đặt trước | Triết |
| 9 | Tổng quan pipeline | `report/figures/pipeline.png` | Trí |
| 10 | Mô hình nền | TF-IDF+LR, RoBERTa, Twitter-RoBERTa-hate, multi-task, DeBERTa | Trí |
| 11 | LLM Qwen2.5 | zero/few-shot, vì sao không dùng làm chính | Trí |
| 12 | Ensemble & stacking | greedy/top-3 + bias, stacking A | Trí |
| 13 | **Ví dụ end-to-end** (thay demo) | 1 bình luận: xác suất từng model → stack → nhãn | Trí |
| 14 | Kết quả | biểu đồ cột macro-F1 A/B các hệ thống; recipe cuối | Trí |
| 15 | Ngữ cảnh & ablation | context không giúp ổn định (`context_ablation.png`) | Trí |
| 16 | Phân tích lỗi | confusion B, implicit ↔ no, 2 ví dụ | Triết |
| 17 | Diễn tập & nộp Codabench | held-out fold 0, quy tắc đóng băng; trạng thái nộp test | Trí |
| 18 | Kết luận, hạn chế, hướng phát triển | + cảm ơn / hỏi đáp | Triết |

Công cụ: dựng `.pptx` (dễ chỉnh tay) hoặc Beamer nếu báo cáo làm LaTeX — quyết định ở bước 1.

---

## 6. Câu hỏi phản biện nên chuẩn bị
- Vì sao chia fold theo video, không chia ngẫu nhiên?
- Điểm CV có bị lạc quan không (cross-fitting chỉ ở tầng quyết định)?
- Vì sao thêm ngữ cảnh video lại không giúp?
- Vì sao không dùng LLM làm hệ thống chính?
- Lớp implicit thấp nhất — đã thử gì, còn hướng nào?
- Phân công: mỗi người làm phần nào?

---

## 7. Quyết định cần user chốt
1. Định dạng báo cáo: LaTeX (gợi ý) hay Word — phụ thuộc quy cách GV.
2. Có làm file 65 mẫu không (gợi ý: **có**, vì cả 2 nhóm kì trước đều nộp).
3. Thời lượng thuyết trình và mẫu slide của môn.
4. Che từ xúc phạm trong ví dụ (gợi ý: che một phần, ví dụ `f*g`).
5. Tên giảng viên hướng dẫn của lớp mình.
