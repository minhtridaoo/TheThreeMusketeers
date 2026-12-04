# Chạy notebook 04 → 08 trên Kaggle

Thư mục này có 2 file cần dùng:

| File | Là gì |
|---|---|
| `sqe_bundle.zip` | Code `src/`, các notebook 03–08, file chia fold, kết quả đã có của notebook 03 và file dữ liệu EN. Upload file này lên Kaggle thành một **dataset** |
| `kaggle_runner.ipynb` | Notebook điều phối: chạy lần lượt 04 → 05 → 07 → 08 rồi nén kết quả |

Notebook 03 đã chạy xong trên máy nhà; kết quả có sẵn trong bundle, nên Kaggle không train lại phần đó.

---

## Bước 1 – Upload bộ code thành dataset (làm một lần)

1. Vào kaggle.com → **Datasets** → **New Dataset**.
2. Kéo thả `sqe_bundle.zip` vào. Kaggle sẽ tự giải nén.
3. Đặt tên, ví dụ `s `.
4. ⚠️ Để chế độ **Private**. Trong bundle có dữ liệu của ban tổ chức, và bạn đã ký Data Usage Agreement, nên **không được** để Public hay chia sẻ cho người ngoài nhóm.
5. Bấm **Create**.

## Bước 2 – Tạo notebook trên Kaggle

1. **Code** → **New Notebook** → menu **File** → **Import Notebook** → chọn `kaggle_runner.ipynb`.
2. Ở panel bên phải (**Settings**):
   - **Accelerator:** `GPU T4 x1` (hoặc `GPU P100`). Không cần T4 x2, vì code chỉ dùng 1 GPU.
   - **Internet:** `On`. Cần bật để tải `roberta-base`, `deberta-v3-base`... từ Hugging Face. Tài khoản phải xác minh số điện thoại thì mới bật được.
3. **Add Input** → **Your Work / Datasets** → chọn `sqe-bundle`.

## Bước 3 – Chạy

1. Chạy thử **2 ô code đầu** ở chế độ tương tác (Shift+Enter). Ô thứ 2 phải in ra tên GPU và không báo lỗi thiếu dữ liệu.
2. Sau đó bấm **Save Version** → **Save & Run All (Commit)** → **Save**. Kaggle sẽ chạy nền toàn bộ notebook (đóng trình duyệt vẫn chạy, tối đa 12 giờ).
   - Thời gian ước tính trên T4: **3–4 giờ**. Riêng notebook 04 có 10 lượt train 5 fold.
   - Quota GPU miễn phí khoảng 30 giờ/tuần, nên một lần chạy là đủ.
3. Theo dõi tiến độ: vào trang notebook → tab **Versions/Logs**. Cứ mỗi phút log in một dòng `✓ train xong: ...`.

## Bước 4 – Tải kết quả về máy

1. Khi chạy xong, mở version vừa chạy → tab **Output** → tải `ket_qua_kaggle.zip`.
2. Giải nén. Bên trong có thư mục `SemEval2027_Task8/`, gồm `outputs/` và `notebooks/`.
3. Chép **đè** thư mục đó lên `C:\Users\Public\Documents\NĂM 3\NLP\Đồ án\SemEval2027_Task8\`.
   - Các notebook 04, 05, 07, 08 trên máy sẽ được thay bằng bản đã chạy, có đủ bảng và biểu đồ.
   - `outputs/results/all_results.csv` sẽ có đầy đủ mọi dòng kết quả.
4. Mở từng notebook theo thứ tự 04 → 05 → 07 → 08 để đọc. Mỗi notebook có mục **Kết luận** đang để trống ("viết sau khi chạy xong"). Đây là phần **bạn tự viết** dựa trên các bảng số. Viết xong có thể nhờ mình xem lại.

## Notebook 06 (LLM) – runner Kaggle riêng

Đã có `kaggle_runner_06.ipynb` và `sqe_nb06_bundle.zip` dành riêng cho Qwen trên T4.
Làm theo [hướng dẫn notebook 06](HUONG_DAN_KAGGLE_06.md): chạy smoke trước, rồi full.
Runner ở trên vẫn chỉ chạy 04 → 05 → 07 → 08.
Kết quả 06 được nhập bằng `merge_nb06_results.py`; không replace toàn bộ dự án và không cần chạy lại notebook 08.

---

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| `KHÔNG CÓ GPU` / assert GPU | Settings → Accelerator → GPU T4 x1 |
| Lỗi tải model (`ConnectionError`, `OSError ... huggingface`) | Settings → Internet → On |
| `CUDA out of memory` (thường với deberta) | Trong `src/sqe/train.py`, mục `ENCODERS`, đổi deberta thành `batch_size=4, accum=4`. Nén lại bundle rồi upload thành **New Version** của dataset |
| `StopIteration` ở ô đầu | Chưa Add Input dataset `sqe-bundle` |
| Lỗi khác | Copy khoảng 30 dòng cuối của log và gửi cho mình |

**Ghi chú về độ lặp lại:** Notebook 03 chạy trên GPU của máy nhà (bf16), còn 04–05 chạy trên T4 của Kaggle (fp16). Hai môi trường có thể khiến điểm lệch nhau khoảng ±0,01 kể cả khi cùng seed. Vì vậy notebook 04 dùng quy tắc "phải thắng ≥ 4/5 fold" thay vì chỉ so số trung bình.
