# Chạy notebook 06 trên Kaggle T4

Bộ này chỉ chạy LLM Qwen2.5-7B cho A/B tiếng Anh; không train lại 04–05 và không gọi 07–08.
Model giữ đúng họ đã định: `qwen2.5:7b-instruct-q4_K_M` qua Ollama.
Kết quả dùng 599 mẫu fold 0, không phải macro-F1 trung bình 5 fold.

## 1. Hai file cần upload

- `sqe_nb06_bundle.zip`: dataset **Private** mới, tên gợi ý `sqe-nb06-bundle`.
- `kaggle_runner_06.ipynb`: import vào một notebook Kaggle **Private** mới.

Không dùng runner cũ vì runner đó không chạy notebook 06. Add Input dataset mới nói trên;
không cần gắn dataset bundle cũ. Gói mới đã gồm dữ liệu EN, folds và OOF cần so sánh.

Settings: bật **GPU T4** và **Internet**. Nếu giao diện chỉ có T4 x2, cũng dùng được;
runner hiện dùng GPU đầu tiên. Không cần mở Ollama trên máy nhà hay cấp API key.

## 2. Chạy thử trước

Trong cell cấu hình, giữ:

```python
MODE = "smoke"
NUM_CTX = 4096
RESUME_INPUT = ""
```

Chạy các cell theo thứ tự. Lần đầu tải Ollama khoảng 1,44 GB và model khoảng 4,7 GB,
cộng tokenizer nhỏ; thời gian tải không nằm trong ước tính inference.
Server Ollama chạy trên máy Kaggle và được kiểm tra GPU trước khi chấm.

Runner đo **20 mẫu × 4 cấu hình**. Kết thúc phải thấy `TRẠNG THÁI: smoke_complete`.
Runner in luôn bảng tốc độ và ước tính tổng thời gian bên dưới dòng trạng thái.
Tải `ket_qua_nb06_kaggle.zip`, mở notebook 06 trong ZIP để xem bảng thời gian.
Hoặc xem `outputs/results/llm_smoke_benchmark.csv`. Đây chưa phải điểm báo cáo.

Runner in nhịp tiến độ mỗi 15 giây, gồm cấu hình hiện tại, số mẫu đã xong và ETA của lượt đó.
Không cam kết thời gian hoàn thành trước khi đo trên GPU thực tế.

## 3. Chạy đủ

Đổi `MODE = "full"`, rồi **Save Version → Save & Run All**.
Chế độ full chạy đủ:

| Thí nghiệm | Số mẫu |
|---|---:|
| Zero-shot A | 599 |
| Zero-shot B | 599 |
| Few-shot A (4 ví dụ từ fold 1–4) | 599 |
| Few-shot B (6 ví dụ từ fold 1–4) | 599 |

Tổng 2.396 dự đoán. Model chỉ sinh nhãn JSON ngắn; không fine-tune.
Few-shot và zero-shot có thể khác nhiều về tốc độ vì độ dài prompt khác nhau.

Chỉ coi là xong khi dòng cuối ghi **`TRẠNG THÁI: complete | MODE: full`**.
Nếu giao diện Kaggle báo thành công nhưng dòng này là `failed`, thí nghiệm chưa xong:
runner chủ động giữ ZIP và log để cứu tiến độ thay vì làm mất output.

## 4. Nếu phiên bị ngắt hoặc cần chạy tiếp

- Tải `checkpoint_nb06.zip` (được cập nhật khoảng mỗi phút khi notebook đang chạy),
  hoặc `ket_qua_nb06_kaggle.zip` của lượt trước. Cache ghi sau mỗi dự đoán thành công.
- Upload checkpoint thành dataset **Private**, Add Input vào phiên mới.
- Điền `RESUME_INPUT` là đường dẫn thư mục dataset đó trong `/kaggle/input/...`.
  Dùng đúng đường dẫn hiển thị trong Input của Kaggle; không đoán tên đường dẫn.
- Checkpoint phải được giải nén thành cây thư mục có `SemEval2027_Task8/outputs/llm_cache`.
  Nếu Kaggle giữ nguyên ZIP, giải nén trước khi upload dataset resume.
- Chạy lại cùng model, prompt, NUM_CTX và dữ liệu. Cache khác fingerprint không được dùng lại.

Cache trong RAM/ổ tạm của phiên đã mất không tự phục hồi: phải có ZIP hoặc output version
đã lưu trước đó. Nếu không giữ cache smoke, lượt full chỉ cần chạy lại 80 dự đoán nhỏ đó.

## 5. Tải kết quả full và nhập về dự án

Tải `ket_qua_nb06_kaggle.zip`, giải nén ra một thư mục riêng. **Không replace toàn bộ dự án.**
Gói này không mang theo bảng tổng hợp cũ hoặc notebook 04–05/07–08.

Mở PowerShell tại thư mục `Đồ án`, chạy (sửa đường dẫn Downloads theo thư mục vừa giải nén):

```powershell
& 'C:\Python314\python.exe' -X utf8 '.\kaggle\merge_nb06_results.py' --source 'C:\Users\ADMIN\Downloads\ket_qua_nb06_kaggle'
```

Script kiểm tra đủ 4 cấu hình × 599 ID, đối chiếu nhãn thật/fold/điểm, rồi nhập riêng
notebook 06 và output LLM. Nó sao lưu các file bị thay đổi và bảng chung trước khi ghép.
Zero-shot/few-shot được giữ thành 4 dòng riêng biệt; nhập lại không tạo dòng trùng.

## 6. Output mong đợi

- `notebooks/06_llm_zero_few_shot.ipynb`: đã chạy, có bảng và hình.
- `outputs/results/llm_results_fold0.csv`: đúng 4 dòng kết quả Qwen.
- `outputs/results/llm_comparison_fold0.csv`: so với các baseline trên cùng fold 0.
- `outputs/results/llm_confusion_fold0.png`: 4 confusion matrix.
- `outputs/llm_predictions/`: 4 file nhãn dự đoán theo fingerprint; không giả lập xác suất.
- `outputs/llm_cache/`: journal JSONL, cấu hình, phiên bản model, trạng thái và thông tin môi trường.

File dự đoán LLM không đặt vào `outputs/oof`, tránh bị notebook 07–08 hiểu nhầm là dự đoán
đủ 2.989 mẫu với xác suất từng lớp. Không cần chạy lại notebook 08 để thêm bảng LLM.

## 7. Đọc kết quả đúng phạm vi

- So sánh trên **đúng fold 0**. Cột std của LLM để trống, không diễn giải thành độ ổn định 5 fold.
- Qwen dùng title + description + comment, baseline trong bảng dùng comment; ghi rõ khác biệt input.
- Đây là Qwen 4-bit với prompt của nhóm, không tuyên bố tái lập chính xác baseline BTC.
- Không lấy ví dụ few-shot từ fold 0. Không sửa prompt theo điểm rồi gọi fold 0 là test độc lập.
- Điền phần kết luận notebook sau khi xem số liệu. Các lỗi DeBERTa/ensemble thuộc bước khác,
  không được bộ chạy này sửa hay ghi đè.

## Khi có lỗi

| Hiện tượng | Xử lý |
|---|---|
| Không thấy `sqe06_manifest.json` | Add Input đúng dataset mới; ZIP runner hỗ trợ giữ nguyên hoặc Kaggle tự giải nén |
| `nvidia-smi`/GPU không sẵn sàng | Kiểm tra Accelerator; xem `nb06_logs/ollama_server.log` |
| Phiên bản Ollama khác | Restart Session để dùng bản được ghim trong runner |
| Prompt vượt giới hạn | Tăng `NUM_CTX` từ 4096 lên 8192 rồi chạy lại smoke; fingerprint sẽ đổi |
| Download/API lỗi | Kiểm tra Internet; giữ ZIP cache và log để chạy tiếp |
| JSON không hợp lệ sau 3 lần | Dừng tại mẫu lỗi, lưu phản hồi gốc; không tự tính lỗi thành nhãn `no` |
| Out of memory | Restart Session, chỉ chạy notebook 06; kiểm tra server chỉ dùng một request đồng thời |

Nguồn: [Ollama Linux](https://docs.ollama.com/linux),
[GPU support](https://docs.ollama.com/gpu),
[Qwen model](https://ollama.com/library/qwen2.5:7b-instruct-q4_K_M),
[structured output](https://docs.ollama.com/capabilities/structured-outputs).

Kiểm tra cục bộ ngày 14/10/2026: **15 test đạt**, gồm cấu trúc notebook/bundle,
cache/resume, xử lý lỗi, xuất/nhập kết quả, bảo toàn bảng cũ và lưu notebook khi lỗi.
Các bài test dùng phản hồi model giả lập, không phải điểm Qwen thực tế.

Đã kiểm tra tokenizer Qwen thật trên toàn bộ 599 prompt/cấu hình: số token lớn nhất
lần lượt là **846 / 878 / 1.568 / 2.173** (zero A / zero B / few A / few B), nằm trong
`NUM_CTX=4096` sau khi cộng phần dự phòng. Không tải trọng số 7B để kiểm tra cục bộ.
Tốc độ và khả năng chạy toàn bộ trên T4 vẫn cần xác nhận bằng lượt smoke trên Kaggle.
