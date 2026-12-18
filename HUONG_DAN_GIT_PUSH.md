# Hướng dẫn commit + push phần báo cáo/slide (chia nhỏ commit hợp lý)

Repo: `https://github.com/minhtridaoo/TheThreeMusketeers` · nhánh làm việc: `claude/sweet-hertz-1d3fd3` → gộp vào `main`.

## Nguyên tắc "nhiều commit" mà vẫn đàng hoàng
- **Mỗi commit = một việc có ý nghĩa** (một chương, một script, một bộ hình…). Lịch sử như vậy vừa nhiều commit vừa đọc được.
- **Không** tạo commit rỗng / sửa một dấu cách để tăng số lượng: giảng viên mở diff là thấy, và GitHub cũng hiển thị rõ.
- **Ai làm phần nào thì người đó commit bằng tài khoản của mình** (`git config user.name` / `user.email` khớp email GitHub). Commit của Triết và Phan Minh Trí nên do chính hai bạn tạo từ máy/tài khoản của họ.
- Khi gộp vào `main`, chọn **"Create a merge commit"**, **không** chọn "Squash and merge" (squash sẽ gộp tất cả thành 1 commit).
- GitHub chỉ tính vào biểu đồ đóng góp các commit nằm trên nhánh mặc định (`main`) và có email trùng email tài khoản.

## Bước 0 – Mở PowerShell đúng thư mục và kiểm tra
```powershell
cd "D:\MINHTRIHOCCODE\HOCKI5\CS221\Đồ án\.claude\worktrees\sweet-hertz-1d3fd3"
git status
git config user.email
```
`git config user.email` phải là email tài khoản GitHub của bạn (hiện là `tridxm@gmail.com`).

## Bước 1 – Commit từng phần (chạy lần lượt, mỗi khối là 1 commit)

**Dọn dẹp & tài liệu chung**
```powershell
git add .gitignore
git commit -m "chore: bỏ qua bản sao lưu báo cáo/slide và file tạm LaTeX"
```
```powershell
git add SemEval2027_Task8/report/KE_HOACH_BAO_CAO_SLIDE.md
git commit -m "docs: kế hoạch hoàn thiện báo cáo, slide và lịch SemEval Task 8"
```
```powershell
git add SemEval2027_Task8/report/BAO_CAO_P5_NHAP.md
git commit -m "docs: bổ sung thành viên, giảng viên và lớp CS221.R12 vào bản nháp"
```
```powershell
git add HANDOFF_CS221.md
git commit -m "docs: cập nhật handoff (nhóm 3 người, thông tin giảng viên)"
```

**Phân tích thủ công 65 mẫu**
```powershell
git add SemEval2027_Task8/report/phan_tich_65_mau/select_65.py
git commit -m "feat(65 mẫu): script chọn 65 mẫu có chủ đích và kiểm tra nhãn"
```
```powershell
git add SemEval2027_Task8/report/phan_tich_65_mau/samples_65.csv SemEval2027_Task8/report/phan_tich_65_mau/thong_ke_65.csv
git commit -m "data(65 mẫu): bảng 65 mẫu kèm nhận xét và thống kê so với toàn bộ dữ liệu"
```
```powershell
git add SemEval2027_Task8/report/phan_tich_65_mau/tex SemEval2027_Task8/report/phan_tich_65_mau/phan_tich_65_mau.tex
git commit -m "docs(65 mẫu): tài liệu LaTeX phân tích thủ công 65 mẫu ngữ liệu"
```
```powershell
git add SemEval2027_Task8/report/phan_tich_65_mau/phan_tich_65_mau.pdf
git commit -m "docs(65 mẫu): xuất bản PDF tài liệu phân tích 65 mẫu"
```

**Báo cáo LaTeX (bản cuối)**
```powershell
git add SemEval2027_Task8/report/bao_cao/final/main.tex SemEval2027_Task8/report/bao_cao/final/chapters/00_bia.tex SemEval2027_Task8/report/bao_cao/final/chapters/00_phan_dau.tex SemEval2027_Task8/report/bao_cao/final/chapters/00_viet_tat.tex
git commit -m "report: khung LaTeX, bìa, lời cảm ơn, tóm tắt và bảng thuật ngữ"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/01_gioi_thieu.tex SemEval2027_Task8/report/bao_cao/final/chapters/02_bai_toan.tex
git commit -m "report: chương 1 giới thiệu và chương 2 phát biểu bài toán"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/03_ngu_lieu.tex
git commit -m "report: chương 3 ngữ liệu, EDA và tóm tắt phân tích 65 mẫu"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/04_tien_xu_ly.tex SemEval2027_Task8/report/bao_cao/final/chapters/05_phuong_phap.tex
git commit -m "report: chương 4 tiền xử lý và chương 5 phương pháp"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/06_thiet_lap.tex
git commit -m "report: chương 6 thiết lập đánh giá (5 fold theo video, macro-F1)"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/07_ket_qua.tex
git commit -m "report: chương 7 kết quả thực nghiệm và diễn tập"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/08_phan_tich_loi.tex SemEval2027_Task8/report/bao_cao/final/chapters/09_ket_luan.tex
git commit -m "report: chương 8 phân tích lỗi và chương 9 kết luận"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/chapters/10_tai_lieu.tex SemEval2027_Task8/report/bao_cao/final/chapters/11_phu_luc.tex
git commit -m "report: tài liệu tham khảo APA và các phụ lục (tái lập, nguồn số liệu, phân công)"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/scripts
git commit -m "report: script vẽ biểu đồ và tái tạo ví dụ end-to-end"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/figures
git commit -m "report: hình và biểu đồ của báo cáo"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/final/main.pdf
git commit -m "report: xuất bản PDF báo cáo cuối"
```

**Hai bản viết song song (lưu lịch sử, tuỳ chọn)**
```powershell
git add SemEval2027_Task8/report/bao_cao/v1
git commit -m "archive: bản báo cáo v1 (theo mẫu LaTeX kì trước)"
```
```powershell
git add SemEval2027_Task8/report/bao_cao/v2
git commit -m "archive: bản báo cáo v2 (bản được chọn làm nền cho bản cuối)"
```

**Slide**
```powershell
git add SemEval2027_Task8/report/slides/assets
git commit -m "slides: logo và biểu tượng UIT cho mẫu slide"
```
```powershell
git add SemEval2027_Task8/report/slides/build_slides.py SemEval2027_Task8/report/slides/export_pdf.ps1
git commit -m "slides: script dựng slide theo mẫu UIT và xuất PDF"
```
```powershell
git add SemEval2027_Task8/report/slides/figs
git commit -m "slides: biểu đồ dùng trong slide"
```
```powershell
git add SemEval2027_Task8/report/slides/Slide_CS221.pptx SemEval2027_Task8/report/slides/Slide_CS221.pdf
git commit -m "slides: bộ slide 25 trang (pptx + pdf), chia 3 người trình bày"
```
```powershell
git add SemEval2027_Task8/report/slides/KICH_BAN_THUYET_TRINH.md
git commit -m "slides: kịch bản thuyết trình, canh giờ và câu hỏi phản biện"
```
```powershell
git add HUONG_DAN_GIT_PUSH.md
git commit -m "docs: hướng dẫn commit và push"
```
Kiểm tra lại: `git status` phải "nothing to commit", `git log --oneline` thấy ~27 commit mới.

## Bước 2 – Push nhánh lên GitHub
```powershell
git push -u origin claude/sweet-hertz-1d3fd3
```
(Lần đầu Git có thể mở cửa sổ đăng nhập GitHub.)

## Bước 3 – Gộp vào `main` (giữ nguyên từng commit)
Cách dễ: lên GitHub → repo → **Compare & pull request** → tạo PR từ `claude/sweet-hertz-1d3fd3` vào `main` → nút merge chọn **Create a merge commit** → Confirm.

Cách dòng lệnh (thư mục gốc đang ở nhánh `main`):
```powershell
cd "D:\MINHTRIHOCCODE\HOCKI5\CS221\Đồ án"
```
```powershell
git pull origin main
```
```powershell
git merge --no-ff claude/sweet-hertz-1d3fd3 -m "Merge: báo cáo, phân tích 65 mẫu và slide CS221"
```
```powershell
git push origin main
```

## Về sau – giữ thói quen commit nhỏ
Mỗi lần sửa xong một việc (điền bảng phân công, sửa một chương, thêm điểm Codabench…) thì commit ngay:
```powershell
git add <file vừa sửa>
git commit -m "report: điền bảng phân công nhiệm vụ"
git push
```
Hai bạn còn lại: `git clone https://github.com/minhtridaoo/TheThreeMusketeers.git`, sửa phần của mình, rồi commit/push bằng tài khoản của chính họ (bạn cần mời họ làm collaborator: GitHub → Settings → Collaborators).
