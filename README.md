# TheThreeMusketeers — Đồ án CS221 (NLP)

SemEval-2027 Task 8 **StereoQueerEval**, Subtask A (stereotype) + B (hate), tiếng Anh.

## Đọc gì trước

| File | Nội dung |
|---|---|
| [HANDOFF_CS221.md](HANDOFF_CS221.md) | Trạng thái hiện tại, việc còn lại — **đọc đầu tiên** |
| [WORKLOG_CS221.md](WORKLOG_CS221.md) | Nhật ký từng phiên làm việc |
| [PIPELINE_VI_TRI_HIEN_TAI.md](PIPELINE_VI_TRI_HIEN_TAI.md) | Sơ đồ pipeline và vị trí hiện tại |
| [SemEval2027_Task8/ROADMAP.md](SemEval2027_Task8/ROADMAP.md) | Kế hoạch các giai đoạn P0–P8-> check lại lịch thi (Deadline 31/12/2026) |

## Cấu trúc

```
SemEval2027_Task8/   mã nguồn (src, scripts, tests), notebooks, outputs, report
kaggle/              runner notebook + script đóng gói/gộp kết quả + hướng dẫn chạy Kaggle
archive/handoff/     handoff các mốc cũ (02/10, 11/10/2026)
```

Không đưa lên git: dữ liệu gốc của ban tổ chức (`StereoQueerEval_SemEval-2027/`, clone từ
[repo chính thức](https://github.com/StereoQueerEval/StereoQueerEval_SemEval-2027)),
các file zip bundle/kết quả Kaggle (tạo lại bằng `kaggle/build_*.py`), file backup `*.bak*`.
