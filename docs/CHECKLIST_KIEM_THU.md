# CHECKLIST ĐỐI CHIẾU & KIỂM THỬ HỆ THỐNG TENSORLAB

Tài liệu đối chiếu trực tiếp toàn bộ yêu cầu đề tài theo 3 mức: **[B] Bắt buộc**, **[N] Nên có**, **[T] Thêm điểm**, cùng vị trí mã nguồn và kết quả xác minh thực tế.

---

## 1. Tài khoản và phân quyền
- [x] **[B] Đăng ký, đăng nhập, đăng xuất, quên mật khẩu**: `backend/app/routers/auth_router.py` (`/api/auth/register`, `/login`, `/forgot-password`, `/reset-password`), `frontend/src/pages/AuthPage.tsx`.
- [x] **[B] 3 vai trò (`student`, `instructor`, `admin`)**: Seed sẵn `hocvien@tensorlab.vn`, `giangvien@tensorlab.vn`, `admin@tensorlab.vn`; tự đăng ký không cho phép gán `admin`.
- [x] **[B] Chặn truy cập trái phép URL & API**: `require_instructor` & `require_admin` trả HTTP `403` cho học viên; giao diện `/instructor`, `/admin` hiển thị màn hình từ chối nếu không đúng vai trò.
- [x] **[B] Cô lập bài nộp & điểm giữa các học viên**: `GET /api/problems/{slug}` và `/api/analytics/dashboard` chỉ lọc `user_id == current_user.id`.
- [x] **[N] Hồ sơ cá nhân, đổi mật khẩu**: `PUT /api/auth/profile`, `POST /api/auth/change-password`, `frontend/src/pages/ProfilePage.tsx`.

## 2. Quản lý khóa học và bài giảng
- [x] **[B] Giảng viên tạo, sửa, xóa khóa học & bài học**: `courses_router.py`, `InstructorPage.tsx` (tab Khóa học & Bài giảng).
- [x] **[B] Học viên ghi danh & xem khóa học của mình**: `CourseEnrollment`, `POST /api/courses/{id}/enroll`, tab `Khóa học của tôi` trên `CoursesPage.tsx`.
- [x] **[B] Văn bản, công thức toán KaTeX, code mẫu chạy thử**: `MarkdownMath.tsx` + nút `Chạy ví dụ` trong `CourseDetailPage.tsx`.
- [x] **[N] Tìm kiếm và lọc theo chủ đề hoặc độ khó**: Bộ lọc trên `CoursesPage.tsx` và `ProblemsPage.tsx` (Track tabs + độ khó + kỹ năng).

## 3. Dữ liệu thực hành
- [x] **[B] Giảng viên tải lên CSV, giới hạn dung lượng & định dạng**: `datasets_router.py` kiểm tra đuôi `.csv`, không rỗng và `<= 5 MB` (HTTP 413).
- [x] **[B] Truy cập dataset ngay trong môi trường code**: Hàm `load_dataset(slug)` tiêm sẵn trong Sandbox.
- [x] **[B] Tách train/test & ẩn test ẩn**: Tập `test_cases.json` được đọc và `unlink()` khỏi đĩa trước khi chạy mã người học; API không trả `solution_code` hay mã test ẩn cho học viên.
- [x] **[N] Xem trước dữ liệu, thống kê cơ bản, biểu đồ phân phối**: `GET /api/datasets/{slug}` trả 20 dòng đầu, min/mean/std/max và histogram từng cột.

## 4. Môi trường code và thực thi
- [x] **[B] Monaco Editor highlight, Run, Submit**: `CodeWorkbench.tsx`.
- [x] **[B] Hiển thị stdout, stderr, thời gian chạy**: Thanh trạng thái & tab Console trong `CodeWorkbench.tsx`.
- [x] **[B] Thư viện sẵn có**: `numpy`, `pandas`, `scikit-learn`, `scipy`, `matplotlib` (và `torch` có sẵn trên máy chủ cục bộ).
- [x] **[B] Không cần cài đặt phía học viên & không sập khi lỗi cú pháp/runtime**: Bắt `SyntaxError`, `MemoryError`, `Exception` và trả JSON sạch.
- [x] **[N] Lưu nháp tự động & Reset về code khởi tạo**: `localStorage` (`tensorlab_draft_<slug>`) trong `ProblemWorkspacePage.tsx`.
- [x] **[T] Ảnh Matplotlib hiển thị ngay trên trình duyệt**: Ghi đè `plt.show()` xuất tối đa 6 ảnh PNG base64 kèm nút tải ảnh.

## 5. Bảo mật Sandbox (Kiểm chứng 3 lớp phòng thủ)
- [x] **[B] Chặn vòng lặp vô hạn (`while True`)**: Timeout `15 giây` qua `subprocess.communicate(timeout=15)`.
- [x] **[B] Chặn cấp phát bộ nhớ quá lớn (`x = [0]*(10**10)`)**: Windows Job Object (`768 MB` ProcessMemoryLimit) / Linux `RLIMIT_AS`.
- [x] **[B] Chặn Fork bomb / tạo quá nhiều tiến trình**: Windows `ActiveProcessLimit = 2` / Linux `RLIMIT_NPROC` + `sys.addaudithook`.
- [x] **[B] Chặn `os.system`, `subprocess`, `open()`, `getattr(__builtins__, '__imp'+'ort__')`**: Lớp 1 AST Guard + Lớp 2 `sys.addaudithook`.
- [x] **[B] Chặn truy cập mạng & đọc tệp ngoài vùng (`pd.read_csv(r'C:\Windows\win.ini')`)**: Lớp 2 `sys.addaudithook` chặn toàn bộ `socket`/`http`/`urllib` và `open()` ngoài stdlib/site-packages.
- [x] **[B] Không đọc được đáp án/test ẩn**: `test_cases.json` bị `unlink()` trước pha thực thi người dùng.
- [x] **[B] Giới hạn dung lượng output (`for i in range(10**5): print(i)`)**: `LimitedStringIO(20000)` cắt gọn an toàn.
- [x] **[N] Nhiều học viên chạy đồng thời không nghẽn**: `threading.Semaphore(4)` trong `sandbox.py`.

## 6. Chấm bài tự động
- [x] **[B] Test công khai + test ẩn, báo từng test & điểm tổng**: `runner.py` + `CodeWorkbench.tsx`.
- [x] **[B] So sánh số thực `np.allclose`, chấm metric ML & seed cố định**: Xác minh toàn bộ 26/26 bài tập mẫu.
- [x] **[N] Gợi ý lỗi thân thiện, lịch sử nộp bài, chống nộp trùng đồng thời**: `_friendly_hint()` (NoneType, shape mismatch, NameError) + `_inflight_submissions` lock trả HTTP `429`.

## 7. Theo dõi tiến độ & trực quan hóa
- [x] **[B] Dashboard học viên & đối chiếu DB thật**: `DashboardPage.tsx` (Radar 8 mảng, xu hướng điểm, tiến độ khóa học).
- [x] **[B] Dashboard giảng viên & học viên tụt lại**: `InstructorPage.tsx` (`at_risk_students`, biểu đồ điểm & tỷ lệ đạt từng bài).
- [x] **[T] Loss curve, Confusion Matrix & Leaderboard**: `MetricVisualizer.tsx` + `GET /api/analytics/leaderboard`.

## 8. Đề xuất nội dung học
- [x] **[B] Logic rõ ràng, giải thích "Vì sao đề xuất", hỗ trợ Cold-start, không gợi ý lại bài đã đạt**: `backend/app/recommender.py`.
- [x] **[T] Đánh giá mô hình đề xuất so với Baseline ngẫu nhiên**: `evaluate_recommender_vs_baseline()` so sánh `Precision@5`, `Prereq Compliance` và `Solved Leak Rate` qua 3 hồ sơ học viên chuẩn.

## 9. Hạ tầng & Tài liệu
- [x] **JWT `alg: none` bị từ chối & không hardcode secret trên Git**: `backend/app/config.py` sinh khóa ngẫu nhiên lưu trong `backend/.secret_key` (đã thêm vào `.gitignore`).
- [x] **Docker Compose 1 lệnh**: `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, cập nhật `README.md`.
