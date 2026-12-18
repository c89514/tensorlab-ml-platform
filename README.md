# TensorLab — Nền tảng Học trực tuyến Hỗ trợ Đào tạo Học máy

**TensorLab** là hệ thống học trực tuyến chuyên biệt cho các môn học về **Học máy (Machine Learning)** và **Khoa học Dữ liệu (Data Science)**, lấy cảm hứng từ mô hình thực hành tương tác của TensorTonic.

## Tính năng chính
1. **Quản lý Khóa học, Bài giảng & Trắc nghiệm**: 6 khóa học chuyên sâu với 18 bài giảng Markdown tích hợp công thức toán học KaTeX, ví dụ Python chạy trực tiếp và 6 bài kiểm tra trắc nghiệm chấm điểm tức thì.
2. **Ngân hàng Bài tập Lập trình ML & Chấm bài Tự động**: 26 bài tập lập trình thực chiến (từ Toán/Tối ưu, Tiền xử lý & Chuỗi thời gian, Học máy cổ điển, NLP/CV/Hệ gợi ý, MLOps Data Drift đến Paper Tracks như Transformer, DDPM, ViT) với kiểm thử công khai và test ẩn theo trọng số.
3. **Python ML Sandbox trên Trình duyệt**: Thực thi trực tiếp mã Python (NumPy, Pandas, Scikit-learn, Matplotlib) trong tiến trình cô lập có bộ kiểm tra bảo mật AST và giới hạn thời gian, không cần cài đặt môi trường phía người học.
4. **Kho Dữ liệu Thực hành & Trực quan hóa**: 5 bộ dữ liệu CSV thực tế (`housing_vn`, `iris_flowers`, `customer_churn`, `student_performance`, `mall_customers`) với bảng xem trước, thống kê mô tả, biểu đồ phân phối và hàm `load_dataset()` tích hợp sẵn.
5. **Theo dõi Tiến độ & Đề xuất Thích ứng (Adaptive Recommendation)**: Biểu đồ Radar 8 mảng năng lực ML, xu hướng điểm số và động cơ gợi ý lộ trình tự động lấp lỗ hổng lý thuyết hoặc đề xuất bài tập vừa sức (ZPD).
6. **Studio Giảng viên**: Thống kê tỷ lệ đạt theo từng bài tập, quản lý khóa học, tạo bài tập mới và tải lên bộ dữ liệu CSV.

## Agent Skills đã tích hợp (`.agents/skills/`)
Dự án tích hợp 8 workspace skills giúp AI agent phát triển, kiểm thử và mở rộng hệ thống nhất quán:

| Skill | Nguồn | Vai trò trong dự án |
| :--- | :--- | :--- |
| `gemini-frontend-design` | `google-gemini/demolab` | Thiết kế giao diện, typography, bố cục và kiểm tra trực quan frontend React. |
| `vercel-react-best-practices` | `vercel-labs/agent-skills` | Tối ưu hiệu năng React, rendering, data fetching và kích thước bundle Vite. |
| `vercel-composition-patterns` | `vercel-labs/agent-skills` | Kiến trúc component React 19 sạch sẽ, tránh boolean prop proliferation. |
| `web-design-guidelines` | `vercel-labs/agent-skills` | Kiểm tra khả năng truy cập (accessibility), tương phản và chuẩn UI/UX. |
| `webapp-testing` | `anthropics/skills` | Tự động hóa kiểm thử E2E web app cục bộ với Playwright và chụp screenshot. |
| `systematic-debugging` | `obra/superpowers` | Quy trình tìm nguyên nhân gốc rễ (root-cause) khi có lỗi backend/frontend. |
| `tensorlab-problem-authoring` | Custom (TensorLab) | Hướng dẫn thêm bài tập ML, Paper Tracks, khóa học, quiz và bộ dữ liệu CSV chuẩn hóa. |
| `fastapi-ml-sandbox-security` | Custom (TensorLab) | Quy chuẩn bảo mật Python Sandbox AST, xác thực PBKDF2/JWT stdlib và upload CSV an toàn. |

## Tài khoản trải nghiệm (Demo)
- **Học viên**: `hocvien@tensorlab.vn` / `123456`
- **Giảng viên**: `giangvien@tensorlab.vn` / `123456`

## Khởi chạy cục bộ
```powershell
# Cách 1: Chạy bằng script tổng hợp
.\start.ps1

# Cách 2: Chạy thủ công từng phần
cd backend; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
cd frontend; npm run dev
```

Truy cập ứng dụng tại `http://localhost:5173`.
