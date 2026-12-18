# TensorLab — Nền tảng Học trực tuyến Hỗ trợ Đào tạo Học máy

**TensorLab** là hệ thống học trực tuyến chuyên biệt cho các môn học về **Học máy (Machine Learning)** và **Khoa học Dữ liệu (Data Science)**, kết hợp quy trình đào tạo LMS (khóa học, bài giảng, dữ liệu thực hành, phân quyền 3 vai trò) với trình biên tập mã nguồn tương tác và chấm bài tự động lấy cảm hứng từ TensorTonic.

## Tính năng chính
1. **Tài khoản & Phân quyền 3 vai trò (`student`, `instructor`, `admin`)**: Đăng ký, đăng nhập, quên/đặt lại mật khẩu, hồ sơ cá nhân, đổi mật khẩu; cô lập dữ liệu bài nộp giữa các học viên; băm mật khẩu `PBKDF2-SHA256` (salt ngẫu nhiên 16 byte, 100.000 vòng) và JWT `HS256` (khóa ký sinh ngẫu nhiên trong `backend/.secret_key` hoặc biến môi trường `TENSORLAB_SECRET_KEY`, chặn thuật toán `none`).
2. **Quản lý Khóa học, Bài giảng & Trắc nghiệm**: 6 khóa học chuyên sâu với 18 bài giảng Markdown + KaTeX, ví dụ Python chạy ngay, 6 bài kiểm tra trắc nghiệm chấm tự động và tính năng ghi danh khóa học (`Khóa học của tôi`).
3. **Ngân hàng Bài tập Lập trình ML & Chấm bài Tự động**: 26 bài tập (Toán/Tối ưu, Tiền xử lý & Chuỗi thời gian, Học máy cổ điển, NLP/CV/RecSys, MLOps Data Drift, và Paper Tracks: Transformer, DDPM, ViT) với test công khai và test ẩn (không ghi lộ trên đĩa khi mã người học chạy), chấm sai số `np.allclose` và ngưỡng metric (`Accuracy`, `F1`, `R²`), hỗ trợ lưu nháp tự động trên trình duyệt.
4. **Python ML Sandbox Phòng thủ 3 lớp (Backend Subprocess)**:
   - **Lớp 1 — AST Guard (`validate_user_code`)**: Chặn import/hàm nguy hiểm (`os`, `sys`, `subprocess`, `open`, `eval`, `exec`, `getattr`, `__globals__`).
   - **Lớp 2 — CPython Runtime Audit Hook (`sys.addaudithook`)**: Chặn truy cập mạng (`socket`, `urllib`, `http`), chặn tạo tiến trình con, và chặn đọc/ghi tệp ngoài vùng thư viện Python/font hệ thống (kể cả qua `pd.read_csv()` hay `np.load()`); chỉ cho phép đọc CSV hợp lệ trong `backend/datasets/` thông qua `load_dataset()`.
   - **Lớp 3 — Giới hạn Tài nguyên Hệ điều hành & Đầu ra**: Windows Job Object (`768 MB` RAM, tối đa `2` tiến trình) hoặc Linux `resource.setrlimit` (`RLIMIT_AS`, `RLIMIT_NPROC`), timeout `15 giây`, cắt ngưỡng stdout/stderr tại `20.000` ký tự và hàng đợi đồng thời (`Semaphore(4)`).
5. **Kho Dữ liệu Thực hành & Trực quan hóa**: 5 bộ dữ liệu CSV (`housing_vn`, `iris_flowers`, `customer_churn`, `student_performance`, `mall_customers`) với bảng xem trước 20 dòng, thống kê mô tả, biểu đồ phân phối và upload CSV dành cho giảng viên (giới hạn định dạng `.csv` và dung lượng `5 MB`).
6. **Theo dõi Tiến độ, Leaderboard & Đề xuất Thích ứng**: Biểu đồ Radar 8 mảng năng lực ML, xu hướng điểm nộp bài, bảng xếp hạng học viên, danh sách học viên cần hỗ trợ cho giảng viên và động cơ Adaptive Recommender (có đánh giá `Precision@5` và độ tuân thủ tiên quyết so với Baseline ngẫu nhiên).

## Kiến trúc & Lưu trữ dữ liệu
- **Frontend**: React 19 + TypeScript + Tailwind CSS v4 + Monaco Editor + Recharts + KaTeX (`frontend/`).
- **Backend**: FastAPI + SQLAlchemy 2.0 + Pydantic v2 (`backend/app/`).
- **Lưu trữ**: Cơ sở dữ liệu quan hệ **SQLite** (`backend/tensorlab.db` gồm 11 bảng ORM, giữ nguyên toàn bộ tài khoản, bài nộp, tiến độ và khóa học sau khi khởi động lại server).

## Tài khoản trải nghiệm (chỉ dùng cho môi trường Local Demo)
> **Cảnh báo bảo mật:** Không sử dụng mật khẩu mẫu `123456` khi triển khai công khai trên Internet; hãy đổi mật khẩu và cấu hình biến môi trường `TENSORLAB_SECRET_KEY`.

- **Học viên**: `hocvien@tensorlab.vn` / `123456`
- **Giảng viên**: `giangvien@tensorlab.vn` / `123456`
- **Quản trị viên (Admin)**: `admin@tensorlab.vn` / `123456`

## Khởi chạy hệ thống
### Cách 1: Chạy trực tiếp trên Windows (PowerShell)
```powershell
.\start.ps1
```
Hoặc chạy thủ công:
```powershell
cd backend; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
cd frontend; npm run dev
```

### Cách 2: Chạy bằng Docker Compose
```bash
docker compose up --build
```
Truy cập ứng dụng tại `http://127.0.0.1:5173` (Backend Swagger Docs: `http://127.0.0.1:8000/docs`).

## Kiểm thử tự động
```powershell
cd backend; python -m pytest tests/test_api.py -v
cd frontend; npm run build
```

## Hạn chế hiện tại & Hướng phát triển
- Trong triển khai cục bộ trên Windows, sandbox sử dụng tiến trình con kết hợp Windows Job Object và `sys.addaudithook` thay vì cô lập container riêng cho mỗi lượt nộp bài; khi triển khai quy mô lớn nhiều người dùng cùng lúc, khuyến nghị chuyển sang kiến trúc container cô lập (Docker/gVisor hoặc Firecracker) kèm hàng đợi tác vụ Redis/Celery.
- Các bài tập Deep Learning hiện chạy mô phỏng bằng NumPy trên CPU; hướng mở rộng tiếp theo là tích hợp node GPU cho huấn luyện PyTorch thực tế.
