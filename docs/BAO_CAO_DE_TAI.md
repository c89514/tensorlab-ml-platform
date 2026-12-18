# BÁO CÁO ĐỀ TÀI
# XÂY DỰNG NỀN TẢNG HỌC TRỰC TUYẾN HỖ TRỢ ĐÀO TẠO HỌC MÁY (TENSORLAB)

**Môn học / Đề tài:** Thiết kế và xây dựng hệ thống học trực tuyến dành cho các môn học về Học máy và Khoa học Dữ liệu  
**Hệ thống triển khai:** TensorLab (`tensorlab-ml-platform`)  
**Công nghệ lõi:** React 19 + TypeScript + Tailwind CSS v4 + Monaco Editor | FastAPI + SQLAlchemy 2.0 + SQLite + Python ML Sandbox  
**Năm thực hiện:** 2026

---

## TÓM TẮT ĐỀ TÀI

Đề tài tập trung thiết kế và xây dựng nền tảng học trực tuyến **TensorLab** hỗ trợ đào tạo chuyên sâu các môn học về Học máy (Machine Learning) và Khoa học Dữ liệu (Data Science). Khác với các hệ thống quản lý học tập truyền thống chỉ dừng ở mức đăng tải tài liệu và bài trắc nghiệm lý thuyết, hoặc các nền tảng luyện code thuần túy thiếu quy trình giảng dạy, TensorLab kết hợp cả ba trụ cột trong một môi trường web thống nhất: (1) quản lý khóa học, bài giảng công thức toán học (KaTeX) và kiểm tra trắc nghiệm; (2) kho dữ liệu thực hành CSV trực quan kèm trình biên tập mã nguồn Python ML Sandbox chạy trực tiếp trên trình duyệt mà không cần cài đặt môi trường cá nhân; và (3) chấm bài tự động đa chiều, trực quan hóa kết quả huấn luyện cùng động cơ đề xuất nội dung học thích ứng theo năng lực của từng học viên.

Hệ thống hiện đã được xây dựng hoàn chỉnh với **6 khóa học**, **18 bài giảng lý thuyết**, **6 bài kiểm tra trắc nghiệm**, **5 bộ dữ liệu CSV thực hành**, **26 bài tập lập trình ML/DL/MLOps/NLP/CV/RecSys** (bao gồm chuỗi bài toán tái hiện kiến trúc bài báo nghiên cứu như Transformer, DDPM, Vision Transformer) và **Studio quản lý dành cho Giảng viên**. Toàn bộ 9 nhóm kiểm thử tự động backend (`pytest`) và quá trình biên dịch giao diện (`tsc -b && vite build`) đều đạt kết quả thành công 100%.

---

## CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT HIỆN TRẠNG

### 1.1. Đặt vấn đề và bối cảnh thực tế
Trong quá trình học tập các môn học về Học máy và Khoa học Dữ liệu ở bậc đại học và đào tạo chuyên sâu, người học thường gặp ba rào cản lớn:
1. **Rào cản cài đặt môi trường:** Sinh viên mới bắt đầu tốn nhiều thời gian xử lý xung đột phiên bản Python, thư viện (`numpy`, `pandas`, `scikit-learn`, `matplotlib`) trên các hệ điều hành khác nhau.
2. **Khoảng cách giữa lý thuyết toán học và mã nguồn:** Việc chỉ đọc công thức đại số tuyến tính hay đạo hàm trên slide dễ khiến người học rơi vào trạng thái hiểu thụ động, trong khi chỉ gọi hàm `model.fit()` lại không nắm được bản chất ổn định số học hay lan truyền ngược.
3. **Thiếu đánh giá và cá nhân hóa lộ trình:** Các bài tập nộp file rời rạc khó phản hồi tức thời cho từng học viên về độ chính xác mô hình (Accuracy, F1, R²), các trường hợp biên hoặc phần kiến thức lý thuyết cần ôn tập lại.

### 1.2. Mục tiêu và phạm vi đề tài
Đề tài đặt ra mục tiêu xây dựng một hệ thống web hoàn chỉnh với các khả năng:
- Quản lý khóa học, bài giảng tương tác (hỗ trợ Markdown + LaTeX/KaTeX và ví dụ Python chạy ngay), bài kiểm tra trắc nghiệm tự động.
- Quản lý kho dữ liệu thực hành (CSV): xem trước dữ liệu bảng, thống kê mô tả từng cột, biểu đồ phân phối tần suất, tải lên/tải xuống và nạp trực tiếp qua hàm `load_dataset()`.
- Cung cấp trình soạn thảo mã nguồn trực tuyến (Monaco Editor) gắn kết Python ML Sandbox cô lập trên backend để viết, thực thi, vẽ đồ thị và chấm bài tự động.
- Theo dõi tiến độ học tập đa chiều, vẽ biểu đồ Radar năng lực trên **8 mảng kỹ năng ML** và đề xuất nội dung học phù hợp theo năng lực từng cá nhân.
- Hỗ trợ phân quyền **Học viên** (`student`) và **Giảng viên** (`instructor`) với Studio quản trị khóa học, bài tập, dữ liệu và theo dõi kết quả lớp học.

### 1.3. Khảo sát và so sánh với các nền tảng liên quan (TensorTonic)
Trong quá trình thiết kế, đề tài tham khảo nền tảng thực hành thuật toán Học máy hiện đại **TensorTonic** (`https://www.tensortonic.com/`) cùng kho bài tập cộng đồng (`priyadip/TensorTonic-Solutions`). Bảng 1.1 trình bày sự so sánh giữa TensorTonic và yêu cầu của hệ thống TensorLab.

| Tiêu chí | TensorTonic | Hệ thống TensorLab (Đề tài) |
| :--- | :--- | :--- |
| **Bản chất hệ thống** | Nền tảng luyện thuật toán ML kiểu "LeetCode cho AI/ML", phục vụ ôn tập phỏng vấn kỹ sư ML. | Hệ thống học trực tuyến toàn diện (ML-LMS) phục vụ đào tạo môn Học máy & Khoa học Dữ liệu. |
| **Quản lý khóa học & Giảng viên** | Theo lộ trình bài tập biên soạn sẵn; không tập trung mô hình lớp học Giảng viên – Học viên. | Có đầy đủ quản lý khóa học, bài giảng lý thuyết, quiz và Studio Giảng viên quản trị nội dung, thống kê lớp. |
| **Kho dữ liệu thực hành (CSV)** | Chủ yếu dùng mảng NumPy/tensor nhỏ trong test case; không có kho quản lý bộ dữ liệu thực tế. | Kho dữ liệu CSV trực quan (preview bảng, thống kê min/mean/max, histogram, upload/download CSV) tích hợp `load_dataset()`. |
| **Dạng bài tập lập trình** | Mạnh về lập trình từng khối từ đầu (from-scratch) và kiến trúc bài báo nghiên cứu (Transformer, DDPM, ViT). | Kế thừa trọn vẹn phong cách from-scratch & Paper Tracks, đồng thời bổ sung bài toán Pipeline xử lý dữ liệu và đánh giá mô hình trên CSV thực tế. |
| **Trực quan hóa kết quả** | Chủ yếu hiển thị log Pass/Fail của từng unit test. | Tự động thu thập ảnh đồ thị `matplotlib`, vẽ đường cong Loss, hiển thị Confusion Matrix và bảng chỉ số `Accuracy/F1/R²`. |
| **Cá nhân hóa lộ trình** | Người học tự lọc bài theo độ khó và chủ đề. | Động cơ Adaptive Recommender tính toán điểm thành thạo 8 miền năng lực và đề xuất bài học/bài tập tiếp theo kèm lý do cụ thể. |

---

## CHƯƠNG 2. PHÂN TÍCH YÊU CẦU VÀ THIẾT KẾ HỆ THỐNG

### 2.1. Phân tích yêu cầu chức năng và phi chức năng
**Yêu cầu chức năng theo vai trò:**
- **Học viên (`student`):** Đăng ký/đăng nhập; xem danh sách khóa học, đọc bài giảng LaTeX, chạy thử ví dụ minh họa và đánh dấu hoàn thành bài giảng; làm bài kiểm tra trắc nghiệm có giải thích chi tiết; giải bài tập lập trình ML trên IDE chia đôi màn hình, chạy thử (`Run`) hoặc nộp chấm tự động (`Submit`); thực nghiệm tự do trên Playground và khám phá kho dữ liệu CSV; theo dõi tiến độ qua Dashboard Radar 8 năng lực và nhận danh sách đề xuất học tập cá nhân hóa.
- **Giảng viên (`instructor`):** Bao gồm toàn bộ quyền học viên, cộng thêm Studio Giảng viên để thống kê tổng quan lớp học (tỷ lệ đạt và điểm trung bình theo từng bài tập, danh sách bài nộp gần đây), tạo/sửa/xóa khóa học, bài giảng, bài tập lập trình kèm test case, và tải lên/xóa bộ dữ liệu CSV mới.

**Yêu cầu phi chức năng:**
- **An toàn thực thi mã:** Ngăn chặn truy cập hệ thống tệp, mạng hoặc thực thi lệnh hệ điều hành từ mã người học bằng kiểm tra AST tĩnh kết hợp tiến trình con cô lập giới hạn thời gian (`15 giây`).
- **Tốc độ & tính ổn định:** Khởi chạy cục bộ gọn nhẹ trên SQLite, tự động khởi tạo dữ liệu mẫu idempotent khi khởi động API.
- **Khả năng truy cập giao diện:** Thiết kế tương phản cao theo hệ thống Archival Paper & Ink (`#F6F7F9`, `#FFFFFF`, `#0F172A`, `#1D4ED8`), hỗ trợ đầy đủ tiếng Việt có dấu và công thức toán KaTeX sắc nét.

### 2.2. Thiết kế kiến trúc tổng thể hệ thống
Hệ thống áp dụng kiến trúc 3 tầng tách biệt giữa Client SPA (React 19 + TypeScript + Vite), Backend REST API (FastAPI) và tầng lưu trữ/thực thi (SQLite + Python ML Sandbox).

![Kiến trúc tổng thể hệ thống TensorLab](figures/fig1_architecture.png)
*Hình 2.1: Kiến trúc tổng thể 3 tầng của nền tảng TensorLab.*

```mermaid
flowchart LR
    Client["Frontend SPA\nReact 19 + Monaco + KaTeX + Recharts"] -->|"/api/* REST JSON"| API["Backend FastAPI\nAuth + Courses + Problems + Datasets + Analytics"]
    API --> DB[("SQLite\ntensorlab.db (9 bảng)")]
    API --> CSV["Kho Dữ liệu\nbackend/datasets/*.csv"]
    API --> Sandbox["Python ML Sandbox\nAST Guard + Subprocess 15s"]
    API --> Rec["Adaptive Recommender\n8 Skill Domains DAG"]
```

### 2.3. Thiết kế Cơ sở dữ liệu
Cơ sở dữ liệu quan hệ được mô hình hóa bằng SQLAlchemy 2.0 ORM (`backend/app/models.py`) gồm **9 bảng**: `users`, `courses`, `lessons`, `lesson_progress`, `datasets`, `problems`, `submissions`, `quizzes`, và `quiz_attempts`.

![Sơ đồ thực thể liên kết ERD](figures/fig2_erd.png)
*Hình 2.2: Sơ đồ thực thể liên kết (ERD) 9 bảng cơ sở dữ liệu.*

| Tên bảng | Khóa chính & Khóa ngoại | Vai trò và các trường dữ liệu chính |
| :--- | :--- | :--- |
| `users` | PK `id` | Lưu thông tin tài khoản (`email` duy nhất, `full_name`, `password_hash`, `role`: `student`/`instructor`, `xp`, `streak_days`, `created_at`). |
| `courses` | PK `id`, FK `created_by` | Quản lý khóa học (`slug`, `title`, `description`, `level`, `category`, `skill_domain`, `thumbnail_color`, `estimated_hours`, `order_index`). |
| `lessons` | PK `id`, FK `course_id` | Bài giảng thuộc khóa học (`slug`, `title`, `content_md` hỗ trợ LaTeX, `code_example`, `duration_minutes`, `order_index`, `skill_domain`). |
| `lesson_progress` | PK `id`, FK `user_id`, `lesson_id` | Theo dõi trạng thái hoàn thành bài giảng (`completed`, `completed_at`). |
| `datasets` | PK `id`, FK `created_by` | Quản lý bộ dữ liệu CSV (`slug`, `name`, `filename`, `task_type`, `row_count`, `col_count`, `target_column`, `source_note`). |
| `problems` | PK `id`, FK `course_id`, `lesson_id`, `dataset_id` | Bài tập lập trình ML (`slug`, `title`, `difficulty`, `skill_domain`, `prerequisites_json`, `description_md`, `starter_code`, `solution_code`, `hints_json`, `test_cases_json`, `xp_reward`). |
| `submissions` | PK `id`, FK `user_id`, `problem_id` | Lưu kết quả chạy và chấm bài (`code`, `status`, `score`, `passed_tests`, `total_tests`, `runtime_ms`, `stdout`, `stderr`, `test_results_json`, `metrics_json`, `plots_json`). |
| `quizzes` | PK `id`, FK `course_id` | Ngân hàng câu hỏi trắc nghiệm gắn với từng khóa học (`title`, `skill_domain`, `questions_json`). |
| `quiz_attempts` | PK `id`, FK `user_id`, `quiz_id` | Lịch sử làm bài kiểm tra trắc nghiệm (`answers_json`, `score`, `correct_count`, `total_count`). |

### 2.4. Thiết kế các nhóm REST API
Toàn bộ API được tổ chức thành 5 router dưới tiền tố `/api`:
- **Auth (`/api/auth`):** `POST /register`, `POST /login`, `GET /me`.
- **Courses & Quizzes (`/api`):** `GET /courses`, `GET /courses/{slug}`, `POST/PUT/DELETE /courses` (Instructor), `POST/PUT/DELETE /lessons` (Instructor), `POST /lessons/{lesson_id}/complete`, `POST /quizzes/{quiz_id}/submit`.
- **Problems & Sandbox (`/api`):** `GET /problems` (lọc theo `difficulty`, `skill_domain`, `search`), `GET /problems/{slug}`, `POST/PUT/DELETE /problems` (Instructor), `POST /problems/{slug}/run`, `POST /problems/{slug}/submit`, `POST /playground/run`.
- **Datasets (`/api/datasets`):** `GET ""`, `GET /{slug}` (trả về metadata, 20 dòng preview, thống kê min/mean/std/max và histogram bins), `GET /{slug}/download`, `POST ""` (upload CSV, Instructor), `DELETE /{dataset_id}` (Instructor).
- **Analytics & Recommendations (`/api/analytics`):** `GET /dashboard`, `GET /recommendations`, `GET /instructor` (Instructor).

### 2.5. Thiết kế Python ML Sandbox và cơ chế chấm bài tự động
Hệ thống thực thi mã Python theo kiến trúc phòng thủ 2 lớp trong `backend/app/sandbox.py`:
1. **Lớp 1 — Kiểm tra tĩnh AST (`validate_user_code`):** Phân tích cây cú pháp trừu tượng `ast.parse(code)`, chặn ngay lập tức nếu phát hiện import module hệ thống (`os`, `sys`, `subprocess`, `shutil`, `socket`, `http`, `urllib`, `requests`, `pathlib`, `importlib`, `ctypes`, `pickle`, v.v.), gọi hàm nguy hiểm (`eval`, `exec`, `compile`, `__import__`, `open`, `getattr`, `setattr`, `globals`, `locals`), hoặc truy cập dunder nhạy cảm (`__subclasses__`, `__globals__`, `__builtins__`, `__code__`, `__mro__`, `__bases__`, `__class__`).
2. **Lớp 2 — Tiến trình con cô lập (`subprocess.run`):** Tạo thư mục tạm riêng biệt bằng `tempfile.TemporaryDirectory()`, chạy `runner.py` với `timeout = 15s`, `MPLBACKEND="Agg"`, `PYTHONUTF8="1"`, `OMP_NUM_THREADS="1"`. Môi trường tiêm sẵn hàm `load_dataset(name)` (kiểm tra chống path-traversal `..`, `/` và chỉ đọc file hợp lệ trong `backend/datasets/`), `log_metrics(dict)` và ghi đè `plt.show()` để xuất tối đa 6 biểu đồ PNG dạng base64. Các test case chấm bài được thực thi tuần tự trong cùng namespace `ns`; với `is_hidden=True`, chi tiết assertion được che giấu nhằm đảm bảo tính công bằng của bài đánh giá.

![Luồng thực thi Python ML Sandbox](figures/fig3_sandbox_flow.png)
*Hình 2.3: Luồng kiểm tra bảo mật AST, thực thi cô lập và chấm bài tự động.*

### 2.6. Thiết kế thuật toán Đề xuất nội dung học thích ứng (Adaptive Recommender)
Mô-đun `backend/app/recommender.py` theo dõi **8 miền kỹ năng Học máy** có quan hệ tiên quyết dạng đồ thị có hướng không chu trình (DAG).

![Đồ thị phụ thuộc 8 mảng kỹ năng](figures/fig4_recommender_domains.png)
*Hình 2.4: Đồ thị phụ thuộc tiên quyết 8 miền kỹ năng và công thức đánh giá năng lực.*

Với mỗi miền kỹ năng $d$, điểm thành thạo `Mastery(d)` trong thang $[0, 100]$ được tính theo công thức kết hợp:
$$\text{Mastery}(d) = 0.70 \times \text{CodingAvg}(d) + 0.20 \times \text{QuizAvg}(d) + 0.10 \times \text{LessonPct}(d)$$
Trong đó điểm mỗi bài lập trình có xét thêm hệ số số lần thử $\text{factor} = \max(0.85, 1.0 - 0.03 \times (\text{attempts} - 1))$. Từ vector năng lực 8 chiều, hàm `get_recommendations()` xếp hạng và trả về 5 đề xuất hàng đầu kèm giải thích:
1. **Củng cố (`remediation_problem`, độ ưu tiên 100):** Các bài tập học viên đã nộp nhưng chưa đạt `100/100`.
2. **Lấp lỗ hổng lý thuyết (`theory_lesson`, độ ưu tiên $\approx 90$):** Các bài giảng chưa hoàn thành thuộc những miền có `Mastery(d) < 55%`.
3. **Vùng phát triển gần (`zpd_problem`, độ ưu tiên $\approx 80$):** Các bài tập chưa giải mà học viên đã đạt ngưỡng tiên quyết (`>= 45%` ở các miền cha) và có độ khó tương xứng năng lực hiện tại.
4. **Kiểm tra trắc nghiệm (`quiz`, độ ưu tiên $65$):** Các bài Quiz chưa từng làm để đánh giá đầy đủ kiến thức lý thuyết.

---

## CHƯƠNG 3. CÀI ĐẶT VÀ TRIỂN KHAI HỆ THỐNG

### 3.1. Cấu trúc thư mục dự án
```text
tensorlab-ml-platform/
├── .agents/skills/                 # 8 Agent Skills (Frontend, React, Testing, Debugging, TensorLab)
├── backend/
│   ├── app/
│   │   ├── main.py                 # Khởi tạo FastAPI, CORS, lifespan seed DB
│   │   ├── config.py               # Đường dẫn DB, thư mục datasets, JWT & Sandbox config
│   │   ├── database.py             # SQLAlchemy 2.0 Engine & SessionLocal
│   │   ├── models.py               # 9 bảng ORM (User, Course, Lesson, Problem, Submission...)
│   │   ├── schemas.py              # Pydantic v2 Request/Response schemas
│   │   ├── auth.py                 # PBKDF2-SHA256 & HS256 JWT thuần stdlib
│   │   ├── sandbox.py              # AST Guard + Subprocess Sandbox + Auto-Grader
│   │   ├── recommender.py          # Đánh giá 8 mảng kỹ năng & đề xuất thích ứng
│   │   ├── seed.py                 # Sinh 5 CSV, 2 tài khoản demo, 4 khóa, 10 bài đầu
│   │   ├── seed_tensortonic.py     # Mở rộng 2 khóa học & 16 bài tập phong cách TensorTonic
│   │   └── routers/                # auth, courses, problems, datasets, analytics
│   ├── datasets/                   # 5 bộ dữ liệu CSV thực hành
│   └── tests/test_api.py           # Bộ kiểm thử tự động pytest
├── frontend/
│   ├── src/
│   │   ├── components/             # Navbar, MarkdownMath, SkillRadarChart, MetricVisualizer, CodeWorkbench
│   │   └── pages/                  # Home, Auth, Dashboard, Courses, CourseDetail, Problems, ProblemWorkspace, Playground, Datasets, Instructor
│   ├── index.html & package.json   # Cấu hình font Plus Jakarta Sans / JetBrains Mono & Vite
├── docs/                           # Báo cáo đề tài (.md, .docx) và sơ đồ minh họa
└── start.ps1 & README.md
```

### 3.2. Kho nội dung đào tạo đã triển khai
Hệ thống tự động khởi tạo dữ liệu mẫu idempotent gồm:
- **6 Khóa học (18 bài giảng KaTeX, 6 bài kiểm tra Quiz):**
  1. *Nền tảng Toán học & Tối ưu hóa cho Học máy* (`beginner`)
  2. *Học máy Có giám sát & Quy trình Đánh giá Mô hình* (`intermediate`)
  3. *Học không giám sát & Khai phá Dữ liệu* (`intermediate`)
  4. *Mạng Nơ-ron & Kiến trúc Transformer từ đầu* (`advanced`)
  5. *NLP, Thị giác Máy tính & Hệ Gợi ý từ đầu* (`intermediate`)
  6. *Tiền xử lý Dữ liệu, Chuỗi thời gian & MLOps Thực chiến* (`intermediate`)
- **5 Bộ dữ liệu thực hành CSV (`backend/datasets/`):**
  - `housing_vn.csv` (200 dòng × 6 cột, hồi quy giá nhà VN)
  - `iris_flowers.csv` (150 dòng × 5 cột, phân loại 3 loài hoa Iris)
  - `customer_churn.csv` (240 dòng × 6 cột, dự báo khách hàng rời bỏ)
  - `student_performance.csv` (180 dòng × 5 cột, hồi quy điểm sinh viên)
  - `mall_customers.csv` (180 dòng × 3 cột, phân cụm khách hàng TTTM)
- **26 Bài tập lập trình ML có bộ test tự động (public + hidden):**

| STT | Slug bài tập | Chủ đề / Track | Độ khó | Kỹ năng chính |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `softmax-from-scratch` | Toán học ML | Cơ bản | Softmax ổn định số học 1D/2D |
| 2 | `gradient-descent-1d` | Tối ưu hóa | Cơ bản | Vòng lặp Gradient Descent & lịch sử hội tụ |
| 3 | `linear-regression-normal-eq` | Hồi quy (`housing_vn`) | Cơ bản | Normal Equation với `np.linalg.pinv`, đạt $R^2 \ge 0.75$ |
| 4 | `logistic-regression-scratch` | Phân loại | Trung cấp | Sigmoid, Binary Cross-Entropy & huấn luyện GD |
| 5 | `knn-iris-classifier` | Phân loại (`iris_flowers`) | Cơ bản | `Pipeline(StandardScaler, KNN)`, Accuracy $\ge 90\%$ |
| 6 | `churn-ml-pipeline` | Đánh giá (`customer_churn`) | Trung cấp | `ColumnTransformer` + `OneHotEncoder`, $F_1 \ge 0.72$ |
| 7 | `kmeans-from-scratch` | Phân cụm (`mall_customers`) | Trung cấp | Thuật toán K-Means bằng broadcasting NumPy |
| 8 | `pca-from-scratch` | Giảm chiều | Trung cấp | Ma trận hiệp phương sai & phân rã trị riêng `eigh` |
| 9 | `relu-and-cross-entropy` | Deep Learning | Trung cấp | ReLU forward/backward & Categorical Cross-Entropy |
| 10 | `scaled-dot-product-attention` | Paper: Transformer | Nâng cao | Attention 2D/3D kèm Causal Masking |
| 11 | `adam-optimizer-step` | Tối ưu hóa | Trung cấp | Mô-men bậc 1/2 & hiệu chỉnh thiên lệch Adam |
| 12 | `focal-loss-binary` | Hàm mất mát | Trung cấp | Binary Focal Loss xử lý mất cân bằng lớp |
| 13 | `info-nce-loss` | Hàm mất mát | Nâng cao | Contrastive Loss InfoNCE chuẩn hóa L2 & nhiệt độ |
| 14 | `zscore-and-minmax` | Tiền xử lý | Cơ bản | Z-Score & Min-Max an toàn với cột hằng số |
| 15 | `kfold-stratified-split` | Tiền xử lý | Cơ bản | Chia K-Fold rời nhau cân bằng kích thước |
| 16 | `exponential-moving-average` | Chuỗi thời gian | Cơ bản | Tính EMA và tạo ma trận Lag Features |
| 17 | `data-drift-psi` | MLOps | Trung cấp | Phát hiện dịch chuyển phân phối dữ liệu bằng PSI |
| 18 | `decision-tree-gini-split` | Học máy cổ điển | Trung cấp | Tính Gini Impurity & tìm ngưỡng chia tối ưu CART |
| 19 | `roc-auc-from-scratch` | Đánh giá mô hình | Trung cấp | Đường cong ROC & tích phân `np.trapezoid` |
| 20 | `tfidf-vectorizer-scratch` | NLP | Trung cấp | Từ điển, Smooth IDF và chuẩn hóa vector L2 |
| 21 | `bleu-score-nlp` | NLP | Trung cấp | Clipped n-gram precision & Brevity Penalty |
| 22 | `iou-bounding-box-cv` | Thị giác Máy tính | Cơ bản | Tính IoU cặp khung & ma trận IoU `(M, N)` |
| 23 | `item-cf-adjusted-cosine` | Hệ Gợi ý | Trung cấp | Adjusted Cosine Similarity trừ trung bình user |
| 24 | `transformers-layer-norm-pe` | Paper: Transformer | Trung cấp | Sinusoidal Positional Encoding & LayerNorm |
| 25 | `ddpm-forward-diffusion` | Paper: DDPM | Nâng cao | Lịch beta tuyến tính & lấy mẫu thuận $x_t$ |
| 26 | `vit-patch-embedding` | Paper: ViT | Nâng cao | Chia patch ảnh `(B, H, W, C)` & ghép CLS token |

### 3.3. Các đoạn mã nguồn cốt lõi của hệ thống

**1. Kiểm tra bảo mật tĩnh AST trong `backend/app/sandbox.py`:**
```python
def validate_user_code(code: str) -> Optional[str]:
    """Static AST security guard for user-submitted Python ML code."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line_info = f"dòng {exc.lineno}" if exc.lineno else "không xác định"
        return f"Lỗi cú pháp (SyntaxError) tại {line_info}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return f"Bảo mật Sandbox: Không được phép import module '{root_pkg}'."
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_pkg = node.module.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return f"Bảo mật Sandbox: Không được phép import từ module '{root_pkg}'."
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                return f"Bảo mật Sandbox: Hàm hệ thống '{node.func.id}()' bị vô hiệu hóa."
        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRS:
                return f"Bảo mật Sandbox: Truy cập thuộc tính '{node.attr}' bị từ chối."
    return None
```

**2. Tính điểm thành thạo 8 miền kỹ năng trong `backend/app/recommender.py`:**
```python
        # Coding component (70%)
        if dom_problems:
            p_scores = []
            solved_count = 0
            for p in dom_problems:
                raw_best = best_problem_score.get(p.id, 0.0)
                attempts = problem_attempts_count.get(p.id, 0)
                if raw_best >= 100.0:
                    solved_count += 1
                factor = max(0.85, 1.0 - 0.03 * max(0, attempts - 1)) if attempts > 0 else 1.0
                p_scores.append(raw_best * factor)
            coding_avg = sum(p_scores) / len(dom_problems)
        else:
            coding_avg = 0.0
            solved_count = 0

        quiz_avg = sum([best_quiz_score.get(q.id, 0.0) for q in dom_quizzes]) / len(dom_quizzes) if dom_quizzes else coding_avg
        lesson_pct = (sum(1 for l in dom_lessons if l.id in completed_lesson_ids) / len(dom_lessons)) * 100.0 if dom_lessons else coding_avg
        mastery = round(0.70 * coding_avg + 0.20 * quiz_avg + 0.10 * lesson_pct, 1)
```

**3. Băm mật khẩu PBKDF2-SHA256 và tạo JWT HS256 thuần stdlib trong `backend/app/auth.py`:**
```python
def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"

def create_access_token(user_id: int, email: str, role: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    now = int(time.time())
    payload = {"sub": str(user_id), "email": email, "role": role, "iat": now, "exp": now + ACCESS_TOKEN_EXPIRE_HOURS * 3600}
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"
```

### 3.4. Giao diện người dùng và hệ thống Agent Skills tích hợp
Giao diện frontend được xây dựng theo hệ thống thiết kế *Archival Lab Paper & Ink + Signal Cobalt* (`#F6F7F9` nền trang, `#FFFFFF` thẻ nội dung, `#0F172A` chữ chính, `#1D4ED8` màu nhấn, `#0E1117` nền tối cho Monaco Editor), kết hợp 2 font **Plus Jakarta Sans** và **JetBrains Mono**. Trang chủ tích hợp sân khấu chạy thử Python trực tiếp (`Scaled Attention`, `Adam Optimizer`, `Data Drift PSI`) giúp người học trải nghiệm ngay mà không cần đăng nhập trước. Bên cạnh đó, dự án đã tích hợp **8 workspace Agent Skills** trong `.agents/skills/` (gồm `gemini-frontend-design`, `vercel-react-best-practices`, `vercel-composition-patterns`, `web-design-guidelines`, `webapp-testing`, `systematic-debugging`, `tensorlab-problem-authoring` và `fastapi-ml-sandbox-security`) để chuẩn hóa quy trình phát triển và mở rộng bài tập.

---

## CHƯƠNG 4. KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN

### 4.1. Kết quả kiểm thử tự động Backend (`pytest`)
Chạy lệnh `python -m pytest tests/test_api.py -v` trên Python 3.13.5 với `FastAPI TestClient` cho kết quả **9/9 ca kiểm thử đều đạt (54.48 giây)**:

| Ca kiểm thử | Nội dung kiểm chứng | Kết quả |
| :--- | :--- | :--- |
| `test_health` | Endpoint `/api/health` trả HTTP 200 | PASSED |
| `test_auth_flow_and_roles` | Đăng ký, đăng nhập, phân quyền 403 Student / 200 Instructor | PASSED |
| `test_courses_lessons_and_quiz` | Đọc khóa học/bài giảng, đánh dấu hoàn thành, chấm quiz tự động | PASSED |
| `test_datasets_list_preview_and_download` | Liệt kê 5 CSV, preview 20 dòng, thống kê histogram, tải CSV | PASSED |
| `test_sandbox_security_guard` | Chặn `import os`, `open(...)`, `__import__('subprocess')` | PASSED |
| `test_playground_matplotlib_and_metrics` | Chụp ảnh PNG base64 `plt.show()` và ghi nhận `log_metrics` | PASSED |
| `test_all_26_seeded_problems_pass_with_solution_and_fail_with_wrong_code` | Chấm toàn bộ **26/26 bài tập ML**: lời giải chuẩn đạt `100/100`, starter code `< 100` | PASSED |
| `test_analytics_dashboard_and_recommendations` | Dashboard trả đủ 8 mảng năng lực Radar và danh sách đề xuất | PASSED |
| `test_instructor_crud_course_and_dataset` | Giảng viên tạo/xóa khóa học và upload/xóa bộ dữ liệu CSV | PASSED |

### 4.2. Kết quả đóng gói Frontend và chạy thực tế
- **Kiểm tra TypeScript & Vite (`npm run build`):** `tsc -b && vite build` biên dịch thành công `2.322` module với mã thoát `0` (sử dụng `@rollup/wasm-node` qua cấu hình `overrides` để tương thích chính sách Windows Application Control).
- **Kiểm tra trình duyệt thực tế:** Ứng dụng chạy đồng thời Backend (`127.0.0.1:8000`) và Frontend (`127.0.0.1:5173`), tải đầy đủ giao diện trang chủ, sân khấu chạy Python, 6 khóa học, 26 bài tập và 5 bộ dữ liệu CSV.

### 4.3. Đánh giá và hướng phát triển tiếp theo
**Ưu điểm đạt được:** Hệ thống gọn nhẹ, khép kín chu trình giảng dạy – thực hành – kiểm thử – đề xuất cá nhân hóa, không yêu cầu cấu hình Docker hay GPU cục bộ khi triển khai thử nghiệm cho lớp học.  
**Hạn chế hiện tại:** Sandbox dùng tiến trình con + AST Guard phù hợp môi trường đào tạo tin cậy nhưng chưa cô lập tài nguyên RAM/CPU ở mức nhân hệ điều hành như container; các bài Deep Learning hiện chạy mô phỏng bằng NumPy trên CPU.  
**Hướng mở rộng:** (1) Đóng gói sandbox bằng Docker/gVisor hoặc Pyodide WebAssembly kết hợp hàng đợi Redis/Celery khi mở rộng quy mô hàng nghìn sinh viên truy cập đồng thời; (2) Hỗ trợ bài tập huấn luyện mạng nơ-ron trên PyTorch/GPU cho các môn Thị giác Máy tính và NLP nâng cao; (3) Tích hợp trợ lý AI giải thích lỗi runtime và gợi ý sửa code theo ngữ cảnh bài tập.

---

## TÀI LIỆU THAM KHẢO
1. FastAPI Documentation — *https://fastapi.tiangolo.com/*
2. React & TypeScript Documentation — *https://react.dev/*
3. Pedregosa et al. (2011), *Scikit-learn: Machine Learning in Python*, JMLR 12.
4. Vaswani et al. (2017), *Attention Is All You Need*, NeurIPS.
5. Ho et al. (2020), *Denoising Diffusion Probabilistic Models*, NeurIPS.
6. Dosovitskiy et al. (2020), *An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale*, ICLR.
7. Nền tảng thực hành thuật toán Học máy TensorTonic — *https://www.tensortonic.com/*
