# Chạy P7 – DeBERTa-v3-base 5 fold trên Kaggle

Mục tiêu: có OOF 5 fold của DeBERTa cho A và B (input `comment`, len 128, 4 epoch, cấu hình giống mọi model khác),
rồi đưa về máy để chạy lại P3. Bản chẩn đoán trên máy (fold 0, B) đã đạt 0,634.

Thư mục `kaggle/` có:

| File | Dùng ở đâu | Làm gì |
|---|---|---|
| `sqe_p7_bundle.zip` | Kaggle (dataset **Private**) | code `src/sqe` (đã sửa nạp fp32 + NFKC), dữ liệu EN, folds, OOF tham chiếu RoBERTa/twitter-roberta; có checksum |
| `kaggle_runner_p7.ipynb` | Kaggle | train 5 fold × A, B, so cặp với RoBERTa, đóng gói `ket_qua_p7_deberta.zip` |
| `merge_p7_results.py` | máy nhà | kiểm tra + nhập OOF vào dự án (không ghi đè, từ chối SMOKE) |
| `rerun_p3_with_backup.py` | máy nhà | sao lưu recipe cũ → chạy lại P3 → so recipe cũ/mới |
| `build_p7_bundle.py` | máy nhà | đóng gói lại bundle nếu sửa code |

## Bước 1 – Upload bundle (một lần)
1. kaggle.com → **Datasets → New Dataset** → kéo `sqe_p7_bundle.zip` vào (Kaggle tự giải nén) → tên ví dụ `sqe-p7`.
2. ⚠️ Để **Private** (có dữ liệu thuộc Data Usage Agreement). **Create**.

## Bước 2 – Tạo notebook
1. **Code → New Notebook → File → Import Notebook** → chọn `kaggle_runner_p7.ipynb`.
2. Settings: **Accelerator = GPU T4 x1** (hoặc P100) · **Internet = On** · **Add Input** → dataset `sqe-p7`.

## Bước 3 – Chạy thử (SMOKE), khoảng 3–5 phút
1. Giữ `SMOKE = True` ở ô đầu → **Run All**.
2. Kiểm tra: ô thứ 3 in "Bundle OK ... checksum khớp"; ô kiểm tra in tên GPU, `transformers ≥ 5`; ô thử ổn định in "loss ... (hữu hạn)"; cuối cùng có `ket_qua_p7_deberta.zip`.
3. Điểm SMOKE ~0,36 / 0,21 là **bình thường** (mỗi fold chỉ train 64 mẫu).

## Bước 4 – Chạy thật
1. Đổi `SMOKE = False` → **Save Version → Save & Run All (Commit)**.
2. Thời gian ước tính trên T4: ~1,5–2 giờ (fp16). Nếu bước thử ổn định báo "fp16 ra NaN → chuyển sang fp32" thì có thể 4–5 giờ, vẫn trong giới hạn 12 giờ.
3. Xem tiến độ ở tab **Logs**: mỗi epoch in một dòng `epoch k: loss … | val macro-F1 …`.

## Bước 5 – Đưa kết quả về máy
1. Mở version vừa chạy → **Output** → tải `ket_qua_p7_deberta.zip` (vài trăm KB).
2. Kiểm tra trước (không ghi gì):
   `C:\Python314\python.exe "...\Đồ án\kaggle\merge_p7_results.py" "<đường dẫn>\ket_qua_p7_deberta.zip" --dry-run`
   → in điểm A/B và so cặp với RoBERTa/twitter-roberta.
3. Nhập thật: chạy lại lệnh trên **không** có `--dry-run`. Script copy 2 OOF + 2 file run và ghi 2 dòng vào `all_results.csv` (notebook "P7").
4. Chạy lại P3 có sao lưu: `C:\Python314\python.exe "...\Đồ án\kaggle\rerun_p3_with_backup.py"`
   → in recipe cũ/mới. Nếu thành phần đổi, checkpoint P4 không còn khớp recipe mới (P6.2 sẽ train lại khi có test).
5. Gửi Claude output của bước 2 và 4 để cập nhật ROADMAP/handoff/worklog.

## Khi gặp lỗi
| Hiện tượng | Cách xử lý |
|---|---|
| `StopIteration` ở ô copy bundle | Chưa Add Input dataset `sqe-p7` |
| assert GPU | Settings → Accelerator → GPU T4 x1 |
| assert transformers ≥ 5 | Thêm ô `!pip install -q "transformers==5.16.1"` ở đầu, Restart, chạy lại |
| Lỗi tải model / tokenizer | Settings → Internet → On |
| `FloatingPointError` khi đang train thật | Đặt `PRECISION = "fp32"` ở ô đầu rồi chạy lại |
| `CUDA out of memory` | Hiếm trên T4 16 GB; nếu gặp thì gửi log cho Claude |

Ghi chú: OOF DeBERTa cũ bị NaN (`deberta_comment_*`) được giữ nguyên làm bằng chứng; kết quả mới mang tên `deberta_p7_comment_*`.
