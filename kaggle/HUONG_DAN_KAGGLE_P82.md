# P8.2 – Diễn tập toàn bộ quy trình dự đoán test trên Kaggle (fold 0 làm "test giả")

> **Diễn tập 2 (v2, từ 27/10):** dùng **`sqe_p82_v2_bundle.zip`** thay cho bundle cũ. Trên Kaggle: mở dataset `sqe-p82` → **New Version** → upload bundle v2 (hoặc tạo dataset mới và CHỈ add dataset đó vào notebook, tránh add cả hai). Import lại `kaggle_runner_p82.ipynb` (bản mới có in bảng biến thể). Các bước còn lại giữ nguyên. Kết quả nhập bằng `import_p82_rehearsal.py` → lưu vào `outputs/p82_rehearsal_v2/`. Không dùng lại cache của lần 1 (định dạng cache đã đổi).

**Vì sao chạy:** recipe hiện hành (A = stacking 10 model, B = DeBERTa + 2 model multi-task + bias) mới chỉ có điểm OOF.
Lần diễn tập này chạy **đúng quy trình sẽ dùng tháng 01/2027** (`scripts/predict_test.py`), nhưng lấy fold 0 (599 mẫu,
video chưa thấy) làm test và **giấu nhãn** → được (1) điểm của toàn hệ thống trên video mới, (2) thời gian chạy thật trên T4,
(3) bằng chứng quy trình chạy trọn không lỗi trước ngày thi.

Mốc so sánh (OOF của recipe trên cùng fold 0): **A 0,7523 · B 0,6322**. Diễn tập dùng ít dữ liệu train hơn (4/5),
nên điểm thấp hơn một chút là bình thường; nếu thấp hơn quá nhiều (> 0,03) thì cần xem lại.

| File trong `kaggle/` | Dùng ở đâu | Làm gì |
|---|---|---|
| `sqe_p82_bundle.zip` | Kaggle (dataset **Private**) | code `src/sqe` (có `stacking.py`, `testtime.py`), `scripts/predict_test.py`, recipe, cấu hình 9 model, dữ liệu EN; có checksum |
| `kaggle_runner_p82.ipynb` | Kaggle | chạy `predict_test.py --pseudo-test-fold 0`, in điểm, đóng gói `ket_qua_p82_rehearsal.zip` |
| `import_p82_rehearsal.py` | máy nhà | kiểm tra file nộp, tự chấm lại, lưu vào `outputs/p82_rehearsal/`, ghi 2 dòng `P8.2` vào master |
| `build_p82_bundle.py` | máy nhà | đóng gói lại nếu sửa code/recipe |

## Bước 1 – Upload bundle
kaggle.com → **Datasets → New Dataset** → kéo `sqe_p82_bundle.zip` → tên ví dụ `sqe-p82` → ⚠️ **Private** → Create.

## Bước 2 – Notebook
**Code → New Notebook → File → Import Notebook** → `kaggle_runner_p82.ipynb`.
Settings: **GPU T4 x1** · **Internet On** · **Add Input** → `sqe-p82`.

## Bước 3 – SMOKE (khoảng 10–15 phút)
Giữ `SMOKE = True` → **Run All**. Phải thấy: "Bundle OK", tên GPU, "11 model cần train", log từng model/fold, cuối cùng có `ket_qua_p82_rehearsal.zip`.
Điểm SMOKE vô nghĩa (mỗi fold chỉ train 64 mẫu) – bình thường.
(Trên máy nhà, bản SMOKE chạy hết 4 phút; chạy lại đọc cache 11/11 model trong 18 giây.)

## Bước 4 – Chạy thật (ước tính 2–3 giờ trên T4)
Đổi `SMOKE = False` → **Save Version → Save & Run All (Commit)**. 9 model transformer × 4 fold (+ 2 TF-IDF).
DeBERTa là phần chậm nhất (~15–20 phút mỗi subtask).

## Bước 5 – Đưa về máy
1. Tải `ket_qua_p82_rehearsal.zip` (tab Output).
2. Kiểm tra: `C:\Python314\python.exe "...\Đồ án\kaggle\import_p82_rehearsal.py" "<zip>" --dry-run`
   → in điểm diễn tập A/B + điểm OOF cùng fold 0 để so.
3. Nhập thật: chạy lại không có `--dry-run`. Gửi Claude output để cập nhật tài liệu.
4. (Diễn tập 2, thêm 04/12) Áp quy tắc quyết định A/B và đóng băng recipe:
   `C:\Python314\python.exe "...\Đồ án\SemEval2027_Task8\scripts\p82_decide_freeze.py"` → chỉ in quyết định;
   kiểm tra xong thì chạy lại với `--apply` (sao lưu `outputs/audit/<ngày>-freeze/before/`, ghi khối `freeze` vào recipe.json).

## Khi gặp lỗi
| Hiện tượng | Xử lý |
|---|---|
| `StopIteration` ở ô copy | Chưa Add Input dataset `sqe-p82` |
| assert GPU / transformers | Bật GPU; nếu transformers < 5 thêm ô `!pip install -q "transformers==5.16.1"` rồi Restart |
| `FloatingPointError` (NaN) | Đặt `PRECISION = "fp32"` rồi chạy lại (model đã xong được đọc lại từ cache nếu cùng phiên) |
| Phiên tương tác bị ngắt | Chạy lại ô `predict_test.py` – các model đã xong đọc từ `/kaggle/working/p82_cache` |
| Lỗi khác | Gửi ~30 dòng cuối log cho Claude |

## Tháng 01/2027 – dùng cùng quy trình cho test thật
`python scripts/predict_test.py --test <file_test_EN.tsv>` (trên Kaggle: sửa ô chạy thành `--test` thay cho `--pseudo-test-fold 0`).
Train trên toàn bộ 2.989 mẫu × 5 fold, ước tính 3–4 giờ trên T4. Kết quả: `A.tsv`, `B.tsv` để nộp lên 2 trang Codabench.
