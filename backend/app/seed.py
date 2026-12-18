import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sqlalchemy.orm import Session

from .auth import hash_password
from .config import DATASETS_DIR
from .models import (
    Course,
    CourseEnrollment,
    Dataset,
    Lesson,
    LessonProgress,
    Problem,
    Quiz,
    QuizAttempt,
    Submission,
    User,
)
from .seed_tensortonic import EXTRA_COURSES_DATA, EXTRA_TENSORTONIC_PROBLEMS


def _generate_csv_datasets() -> list[dict]:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    # 1. housing_vn.csv (200 rows)
    housing_path = DATASETS_DIR / "housing_vn.csv"
    if not housing_path.exists():
        n = 200
        area = rng.uniform(35, 180, n).round(1)
        bedrooms = np.clip((area // 35 + rng.integers(0, 2, n)).astype(int), 1, 5)
        bathrooms = np.clip(bedrooms - rng.integers(0, 2, n), 1, 4)
        distance = rng.uniform(1.0, 18.0, n).round(2)
        age = rng.integers(0, 25, n)
        noise = rng.normal(0, 0.35, n)
        price = (
            1.2
            + 0.055 * area
            + 0.35 * bedrooms
            + 0.2 * bathrooms
            - 0.14 * distance
            - 0.03 * age
            + noise
        )
        price = np.clip(price, 1.5, 15.0).round(2)
        df_h = pd.DataFrame(
            {
                "area_m2": area,
                "bedrooms": bedrooms,
                "bathrooms": bathrooms,
                "distance_center_km": distance,
                "age_years": age,
                "price_billion_vnd": price,
            }
        )
        df_h.to_csv(housing_path, index=False)

    # 2. iris_flowers.csv (150 rows)
    iris_path = DATASETS_DIR / "iris_flowers.csv"
    if not iris_path.exists():
        iris = load_iris()
        df_i = pd.DataFrame(
            iris.data,
            columns=["sepal_length", "sepal_width", "petal_length", "petal_width"],
        )
        df_i["species"] = [iris.target_names[t] for t in iris.target]
        df_i.to_csv(iris_path, index=False)

    # 3. customer_churn.csv (240 rows)
    churn_path = DATASETS_DIR / "customer_churn.csv"
    if not churn_path.exists():
        n = 240
        tenure = rng.integers(1, 60, n)
        monthly_fee = rng.uniform(150, 950, n).round(0)
        support_calls = rng.poisson(1.8, n)
        contract_type = rng.choice(["month-to-month", "one-year", "two-year"], size=n, p=[0.5, 0.3, 0.2])
        usage_gb = rng.uniform(5, 120, n).round(1)
        contract_risk = np.where(contract_type == "month-to-month", 1.3, np.where(contract_type == "one-year", 0.2, -0.8))
        logit = (
            -0.8
            - 0.055 * tenure
            + 0.0025 * monthly_fee
            + 0.65 * support_calls
            + contract_risk
            - 0.015 * usage_gb
            + rng.normal(0, 0.45, n)
        )
        prob = 1 / (1 + np.exp(-logit))
        churn = (prob >= 0.5).astype(int)
        df_c = pd.DataFrame(
            {
                "tenure_months": tenure,
                "monthly_fee": monthly_fee,
                "support_calls": support_calls,
                "contract_type": contract_type,
                "usage_gb": usage_gb,
                "churn": churn,
            }
        )
        df_c.to_csv(churn_path, index=False)

    # 4. student_performance.csv (180 rows)
    student_path = DATASETS_DIR / "student_performance.csv"
    if not student_path.exists():
        n = 180
        study_hours = rng.uniform(2, 25, n).round(1)
        attendance_pct = rng.uniform(55, 100, n).round(1)
        assignments_avg = np.clip(4.5 + 0.16 * study_hours + rng.normal(0, 0.9, n), 2.0, 10.0).round(2)
        sleep_hours = rng.uniform(4.5, 9.0, n).round(1)
        final_score = np.clip(
            1.2 + 0.18 * study_hours + 0.03 * attendance_pct + 0.35 * assignments_avg + rng.normal(0, 0.45, n),
            1.0,
            10.0,
        ).round(2)
        df_s = pd.DataFrame(
            {
                "study_hours": study_hours,
                "attendance_pct": attendance_pct,
                "assignments_avg": assignments_avg,
                "sleep_hours": sleep_hours,
                "final_score": final_score,
            }
        )
        df_s.to_csv(student_path, index=False)

    # 5. mall_customers.csv (180 rows)
    mall_path = DATASETS_DIR / "mall_customers.csv"
    if not mall_path.exists():
        centers = [(25, 25, 78), (55, 52, 48), (85, 82, 82), (82, 22, 18), (30, 75, 22)]
        rows = []
        for idx in range(180):
            c = centers[idx % len(centers)]
            age = int(np.clip(rng.normal(c[0] * 0.5 + 18, 6), 18, 70))
            income = int(np.clip(rng.normal(c[1] + 15, 7), 15, 135))
            spend = int(np.clip(rng.normal(c[2], 8), 1, 99))
            rows.append((age, income, spend))
        df_m = pd.DataFrame(rows, columns=["age", "annual_income_k", "spending_score"])
        df_m.to_csv(mall_path, index=False)

    return [
        {
            "slug": "housing_vn",
            "name": "Giá nhà đô thị Việt Nam",
            "description": "Dữ liệu bất động sản gồm diện tích, số phòng ngủ, phòng tắm, khoảng cách trung tâm, tuổi nhà và giá bán (tỷ VNĐ). Phù hợp bài toán hồi quy tuyến tính và đa biến.",
            "filename": "housing_vn.csv",
            "task_type": "regression",
            "target_column": "price_billion_vnd",
            "source_note": "TensorLab Synthetic VN Housing",
        },
        {
            "slug": "iris_flowers",
            "name": "Phân loại Hoa Iris",
            "description": "Bộ dữ liệu kinh điển 150 mẫu hoa Diên vĩ với 4 đặc trưng hình thái đài/cánh hoa thuộc 3 loài (setosa, versicolor, virginica).",
            "filename": "iris_flowers.csv",
            "task_type": "classification",
            "target_column": "species",
            "source_note": "UCI / Scikit-learn Iris",
        },
        {
            "slug": "customer_churn",
            "name": "Dự báo Khách hàng Rời bỏ (Churn)",
            "description": "Dữ liệu thuê bao dịch vụ viễn thông gồm thời gian gắn bó, cước hàng tháng, số lần gọi hỗ trợ, loại hợp đồng và nhãn churn (0/1).",
            "filename": "customer_churn.csv",
            "task_type": "classification",
            "target_column": "churn",
            "source_note": "TensorLab Telecom Churn",
        },
        {
            "slug": "student_performance",
            "name": "Kết quả Học tập Sinh viên",
            "description": "Dữ liệu khảo sát giờ tự học, tỷ lệ chuyên cần, điểm bài tập trung bình, giờ ngủ và điểm tổng kết môn học.",
            "filename": "student_performance.csv",
            "task_type": "regression",
            "target_column": "final_score",
            "source_note": "TensorLab Edu Analytics",
        },
        {
            "slug": "mall_customers",
            "name": "Phân khúc Khách hàng TTTM",
            "description": "Dữ liệu hành vi mua sắm gồm độ tuổi, thu nhập năm (nghìn USD) và điểm chi tiêu (1-100), dùng cho bài toán phân cụm không giám sát K-Means.",
            "filename": "mall_customers.csv",
            "task_type": "clustering",
            "target_column": "",
            "source_note": "TensorLab Customer Segmentation",
        },
    ]


def seed_database(db: Session) -> None:
    dataset_defs = _generate_csv_datasets()

    # Users
    student = db.query(User).filter(User.email == "hocvien@tensorlab.vn").first()
    if not student:
        student = User(
            email="hocvien@tensorlab.vn",
            full_name="Nguyễn Minh Khôi",
            password_hash=hash_password("123456"),
            role="student",
            xp=260,
            streak_days=5,
            onboarding_completed=True,
            placement_level="intermediate",
        )
        db.add(student)

    instructor = db.query(User).filter(User.email == "giangvien@tensorlab.vn").first()
    if not instructor:
        instructor = User(
            email="giangvien@tensorlab.vn",
            full_name="TS. Trần Quang Hải",
            password_hash=hash_password("123456"),
            role="instructor",
            xp=1200,
            streak_days=14,
            onboarding_completed=True,
        )
        db.add(instructor)

    admin = db.query(User).filter(User.email == "admin@tensorlab.vn").first()
    if not admin:
        admin = User(
            email="admin@tensorlab.vn",
            full_name="Quản trị viên Hệ thống",
            password_hash=hash_password("123456"),
            role="admin",
            xp=1500,
            streak_days=30,
            onboarding_completed=True,
        )
        db.add(admin)
    db.commit()
    db.refresh(student)
    db.refresh(instructor)
    db.refresh(admin)

    # Datasets
    dataset_map: dict[str, Dataset] = {}
    for d in dataset_defs:
        existing = db.query(Dataset).filter(Dataset.slug == d["slug"]).first()
        if not existing:
            df = pd.read_csv(DATASETS_DIR / d["filename"])
            existing = Dataset(
                slug=d["slug"],
                name=d["name"],
                description=d["description"],
                filename=d["filename"],
                task_type=d["task_type"],
                row_count=int(len(df)),
                col_count=int(len(df.columns)),
                target_column=d["target_column"],
                source_note=d["source_note"],
                created_by=instructor.id,
            )
            db.add(existing)
            db.commit()
            db.refresh(existing)
        dataset_map[d["slug"]] = existing

    # ---------------- COURSES & LESSONS (idempotent per-slug) ----------------
    courses_data = [
        {
            "slug": "math-and-optimization-ml",
            "title": "Khóa 1: Nhập môn Học máy, Toán NumPy & Tối ưu hóa",
            "description": "Lộ trình từ con số 0 theo chuẩn ML Cơ bản: hiểu bản chất Học máy, làm chủ ma trận NumPy, trực giác Gradient Descent và hàm Softmax ổn định số học.",
            "level": "beginner",
            "category": "Toán & Tối ưu",
            "skill_domain": "linear_algebra",
            "thumbnail_color": "from-cyan-500 to-blue-600",
            "estimated_hours": 3,
            "order_index": 1,
            "lessons": [
                {
                    "slug": "ml-zero-to-hero-roadmap",
                    "title": "Bài 1.1: Machine Learning là gì & Lộ trình học từ con số 0",
                    "duration_minutes": 20,
                    "order_index": 1,
                    "skill_domain": "linear_algebra",
                    "video_url": "https://www.youtube.com/watch?v=jwPd0QEz7lM",
                    "video_title": "[ML-CB] Chương 0: Machine Learning là gì? Lộ trình từ con số 0 — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Ví dụ đời thường)
Trong lập trình truyền thống, bạn phải viết tay từng câu lệnh `if ... else ...` để máy làm theo. Nhưng với bài toán **nhận diện chữ viết tay** hay **định giá nhà**, có hàng nghìn yếu tố phức tạp không thể liệt kê hết bằng quy tắc cứng.

**Machine Learning (Học máy)** đảo ngược cách làm: thay vì viết luật, ta đưa cho máy tính **dữ liệu đầu vào ($X$)** kèm **đáp án đúng ($y$)** để máy tự tìm ra công thức quy luật $\\hat{y} = f(X)$.

### 2. Công thức tổng quát của một bài toán Học máy
Mọi mô hình Học máy đều xoay quanh 3 thành phần cốt lõi:
- **Mô hình (Model)**: $f_\\theta(X)$ ánh xạ dữ liệu $X$ sang dự đoán $\\hat{y}$ dựa trên bộ tham số $\\theta$.
- **Hàm mất mát (Loss Function)**: $\\mathcal{L}(\\theta)$ đo mức độ sai lệch giữa dự đoán $\\hat{y}$ và thực tế $y$.
- **Thuật toán tối ưu (Optimizer)**: Điều chỉnh $\\theta$ sao cho $\\mathcal{L}(\\theta)$ nhỏ nhất có thể.

### 3. Ví dụ cụ thể từng bước (Dự đoán giá nhà)
Giả sử ta có $2$ căn nhà: căn $50\\text{ m}^2$ giá $2.5$ tỷ, căn $80\\text{ m}^2$ giá $4.0$ tỷ.
1. **Biểu diễn dữ liệu**: $X = [50, 80]$, nhãn $y = [2.5, 4.0]$.
2. **Giả thuyết ban đầu**: Thử đoán $\\hat{y} = 0.04 x$. Khi đó dự đoán là $[2.0, 3.2]$ (sai lệch $0.5$ và $0.8$ tỷ).
3. **Học từ sai số**: Optimizer tăng hệ số từ $0.04$ lên $0.05$, khi đó $\\hat{y} = [2.5, 4.0]$ khớp hoàn toàn với thực tế!

### 4. Lộ trình học trên TensorLab & Lưu ý cho người mới
- **Bước 1**: Nắm vững NumPy (Vector, Ma trận) -> Hiểu Gradient Descent -> Thành thạo Hồi quy & Phân loại -> Tiến tới Mạng Nơ-ron.
- **Mẹo thực hành**: Đừng học vẹt công thức. Mỗi bài giảng trên TensorLab đều có **Video minh họa**, **Code chạy ngay bên dưới** và **Bài tập lập trình** giúp bạn kiểm chứng ngay kết quả.""",
                    "code_example": """import numpy as np

# Ví dụ mô hình đơn giản nhất: đoán giá nhà y = w * dien_tich
dien_tich = np.array([50.0, 80.0, 100.0])
gia_that = np.array([2.5, 4.0, 5.0])

for w in [0.03, 0.04, 0.05]:
    du_doan = w * dien_tich
    mse = np.mean((gia_that - du_doan) ** 2)
    print(f"w = {w:.2f} -> dự đoán = {du_doan}, sai số MSE = {mse:.4f}")""",
                },
                {
                    "slug": "vector-matrix-broadcasting",
                    "title": "Bài 1.2: Vector, Ma trận & Broadcasting trong NumPy",
                    "duration_minutes": 20,
                    "order_index": 2,
                    "skill_domain": "linear_algebra",
                    "video_url": "https://www.youtube.com/watch?v=hKjM5itONgE",
                    "video_title": "[ML-CB] Chương 2.3 (Code): NumPy với Ma trận & Vector — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Tại sao ML dùng Ma trận?)
Hãy hình dung một bảng Excel lưu hồ sơ của $1{,}000$ căn nhà, mỗi căn có $5$ thông tin (diện tích, số phòng ngủ, khoảng cách...). Thay vì xử lý từng ô bằng vòng lặp `for` chậm chạp trong Python, **NumPy** đóng gói cả bảng đó thành một **ma trận** $X \\in \\mathbb{R}^{1000 \\times 5}$ và tính toán song song chỉ trong một dòng lệnh!

### 2. Phép chiếu tuyến tính & Chuẩn vector
- **Dự đoán hàng loạt**: Với ma trận $X \\in \\mathbb{R}^{N \\times D}$, trọng số $w \\in \\mathbb{R}^D$ và bias $b \\in \\mathbb{R}$:
  $$\\hat{y} = Xw + b$$
  Ở đây $+ b$ tự động cộng vào mọi phần tử nhờ cơ chế **Broadcasting** (tự kéo giãn chiều kích thước `1` cho khớp mảng lớn).
- **Chuẩn $L_2$ (Độ dài vector)**: $\\|x\\|_2 = \\sqrt{\\sum_{i=1}^D x_i^2}$.
- **Khoảng cách Euclidean** giữa hai mẫu $u, v$: $d(u, v) = \\|u - v\\|_2$.

### 3. Ví dụ tính tay với ma trận nhỏ
Cho $X = \\begin{bmatrix} 1 & 2 \\\\ 3 & 4 \\end{bmatrix}$ (shape `(2, 2)`) và trung bình từng cột $\\mu = \\begin{bmatrix} 2 & 3 \\end{bmatrix}$ (shape `(1, 2)`):
- Nhờ **Broadcasting**, phép trừ $X - \\mu$ lấy từng hàng của $X$ trừ đi $\\mu$:
  $$X - \\mu = \\begin{bmatrix} 1-2 & 2-3 \\\\ 3-2 & 4-3 \\end{bmatrix} = \\begin{bmatrix} -1 & -1 \\\\ 1 & 1 \\end{bmatrix}$$

### 4. Lỗi thường gặp & Mẹo lập trình
- **Lỗi lệch shape `(N,)` và `(N, 1)`**: Nếu tính `X.mean(axis=0)` mà quên `keepdims=True`, một số phép chia có thể trượt trục âm thầm mà không báo lỗi!
- **Mẹo vàng**: Luôn in `arr.shape` khi debug và luôn truyền `axis=..., keepdims=True` vào `np.sum`, `np.mean`, `np.max`.""",
                    "code_example": """import numpy as np

X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
# Chuẩn hóa Z-score theo từng cột (axis=0) với keepdims=True
mean = np.mean(X, axis=0, keepdims=True)
std = np.std(X, axis=0, keepdims=True)
X_norm = (X - mean) / std
print("Shape gốc:", X.shape, "-> Shape mean:", mean.shape)
print(np.round(X_norm, 3))""",
                },
                {
                    "slug": "gradient-descent-intuition",
                    "title": "Bài 1.3: Đạo hàm & Thuật toán Gradient Descent",
                    "duration_minutes": 20,
                    "order_index": 3,
                    "skill_domain": "optimization",
                    "video_url": "/api/videos/tensorlab_gradient_descent.mp4",
                    "video_title": "Video bài giảng TensorLab (Bài 1.3): Trực quan hóa Gradient Descent & Learning Rate",
                    "content_md": """### 1. Trực giác dễ hiểu (Đi xuống núi trong sương mù)
Hãy xem video minh họa TensorLab ở trên! Tưởng tượng bạn bị bịt mắt đứng trên sườn đồi và muốn đi xuống đáy thung lũng thấp nhất. Bạn không nhìn thấy toàn bản đồ, nhưng có thể **cảm nhận độ dốc dưới chân** và bước một bước **ngược hướng dốc lên**. Lặp lại quá trình đó, bạn sẽ tiến dần về đáy.

Trong Học máy, "độ cao ngọn đồi" chính là **hàm mất mát** $\\mathcal{L}(\\theta)$, còn "độ dốc" chính là **đạo hàm** $\\nabla_\\theta \\mathcal{L}(\\theta)$.

### 2. Công thức cập nhật & Ý nghĩa từng ký hiệu
$$\\theta_{t+1} = \\theta_t - \\eta \\nabla_{\\theta} \\mathcal{L}(\\theta_t)$$
- $\\theta_t$: Giá trị tham số hiện tại ở bước $t$.
- $\\nabla_{\\theta} \\mathcal{L}(\\theta_t)$: Gradient (hướng dốc tăng nhanh nhất). Dấu trừ giúp ta đi **xuống dốc**.
- $\\eta > 0$ (**Learning Rate / Tốc độ học**): Độ dài mỗi bước chân.

### 3. Ví dụ tính tay từng bước
Giả sử muốn tìm đáy của hàm $L(\\theta) = (\\theta - 3)^2$, ta biết đạo hàm $L'(\\theta) = 2(\\theta - 3)$. Xuất phát từ $\\theta_0 = -1.0$ với $\\eta = 0.25$:
- **Bước 1**: Độ dốc $L'(-1) = 2(-1 - 3) = -8$. Cập nhật: $\\theta_1 = -1.0 - 0.25 \\times (-8) = 1.0$. (Loss giảm từ $16$ xuống $4$!)
- **Bước 2**: Độ dốc $L'(1) = 2(1 - 3) = -4$. Cập nhật: $\\theta_2 = 1.0 - 0.25 \\times (-4) = 2.0$. (Loss giảm tiếp còn $1$!)

### 4. Ảnh hưởng của Learning Rate $\\eta$ & Lỗi thường gặp
- **$\\eta$ quá nhỏ** (vd `0.001`): Đi từng bước tí hon, mất hàng nghìn vòng lặp mới tới đích.
- **$\\eta$ quá lớn** (vd `1.05`): Bước nhảy quá dài, vọt qua đáy thung lũng sang bờ đối diện và làm Loss nổ tung (`overflow` / `NaN`).
- **Mẹo thực hành**: Luôn vẽ đồ thị Loss theo số bước lặp. Nếu thấy Loss tăng vọt, hãy giảm `lr` xuống 10 lần ngay.""",
                    "code_example": """import numpy as np

# Cực tiểu hóa f(x) = (x - 3)^2 -> f'(x) = 2(x - 3)
x = -3.5
lr = 0.25
for step in range(10):
    grad = 2.0 * (x - 3.0)
    x = x - lr * grad
    print(f"Bước {step+1:2d}: x = {x:.4f}, grad = {grad:+.4f}, f(x) = {(x-3)**2:.5f}")""",
                },
                {
                    "slug": "softmax-and-numerical-stability",
                    "title": "Bài 1.4: Hàm Softmax & Ổn định Số học",
                    "duration_minutes": 20,
                    "order_index": 4,
                    "skill_domain": "linear_algebra",
                    "video_url": "https://www.youtube.com/watch?v=fXxkoNFY-lA",
                    "video_title": "[ML-CB] Chương 4.1: Mô hình Softmax Regression — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Biến điểm thô thành xác suất %)
Khi mô hình phân loại $3$ con vật (Mèo, Chó, Chim) trả ra điểm thô (logits) là `[2.0, 1.0, 0.1]`, con người rất khó biết độ tự tin là bao nhiêu %. Hàm **Softmax** biến dãy số bất kỳ thành phân phối xác suất dương có tổng đúng bằng $100\\%$ (`[0.659, 0.242, 0.099]`).

### 2. Công thức gốc & Vấn đề tràn số (Overflow)
$$\\text{softmax}(z_i) = \\frac{e^{z_i}}{\\sum_{j=1}^{K} e^{z_j}}$$
**Lỗi chết người**: Máy tính 64-bit chỉ biểu diễn được đến khoảng $e^{709}$. Nếu mạng nơ-ron sinh ra $z_i = 1000$, Python trả về `e^1000 = inf`, dẫn tới `inf / inf = NaN` và làm hỏng toàn bộ mô hình!

### 3. Giải pháp Log-Sum-Exp Trick & Ví dụ tính tay
Ta trừ đi phần tử lớn nhất $c = \\max_j z_j$ trước khi lấy mũ:
$$\\text{softmax}(z_i) = \\frac{e^{z_i - c}}{\\sum_{j=1}^{K} e^{z_j - c}}$$
**Ví dụ**: Với `z = [1000, 1001, 999]`, ta chọn $c = 1001$. Khi đó vector dịch chuyển là `z - c = [-1, 0, -2]`. Số mũ lớn nhất bây giờ là $e^0 = 1$, hoàn toàn an toàn mà tỷ lệ xác suất không hề thay đổi!

### 4. Lỗi thường gặp khi code Softmax cho Batch 2D
Khi `x` là ma trận shape `(N, K)` ($N$ mẫu cùng lúc), nhớ dùng `np.max(x, axis=-1, keepdims=True)` và `np.sum(..., axis=-1, keepdims=True)` để mỗi hàng tự chuẩn hóa thành tổng $1.0$ thay vì gộp cả ma trận.""",
                    "code_example": """import numpy as np

logits = np.array([1000.0, 1001.0, 999.0])
shifted = logits - np.max(logits, axis=-1, keepdims=True)
probs = np.exp(shifted) / np.sum(np.exp(shifted), axis=-1, keepdims=True)
print("Xác suất:", np.round(probs, 4), "Tổng:", probs.sum())""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra Khóa 1: Nhập môn ML, Toán học & Gradient Descent",
                "skill_domain": "linear_algebra",
                "questions": [
                    {
                        "id": "q1",
                        "question": "(Bài 1.1) Điểm khác biệt cốt lõi giữa Machine Learning và lập trình truyền thống là gì?",
                        "options": [
                            "Machine Learning không cần dữ liệu đầu vào",
                            "Thay vì viết tay quy tắc cứng if-else, mô hình tự học quy luật từ dữ liệu và đáp án",
                            "Machine Learning chỉ chạy được trên ngôn ngữ C++",
                            "Lập trình truyền thống luôn chính xác hơn với ảnh và văn bản",
                        ],
                        "correct_index": 1,
                        "explanation": "ML sử dụng dữ liệu (X, y) và thuật toán tối ưu để tự tìm tham số mô hình thay vì liệt kê luật thủ công.",
                    },
                    {
                        "id": "q2",
                        "question": "(Bài 1.2) Cho ma trận X có shape (100, 5) và vector w có shape (5,). Kết quả X @ w có shape là bao nhiêu?",
                        "options": ["(5, 100)", "(100,)", "(100, 5)", "(5,)"],
                        "correct_index": 1,
                        "explanation": "Phép nhân ma trận (100, 5) với vector (5,) cho ra vector 1D có shape (100,).",
                    },
                    {
                        "id": "q3",
                        "question": "(Bài 1.3) Trong Gradient Descent x_{t+1} = x_t - lr * grad, điều gì xảy ra nếu learning rate (lr) quá lớn?",
                        "options": [
                            "Mô hình luôn hội tụ nhanh hơn về đúng cực tiểu toàn cục",
                            "Gradient tự động bằng 0",
                            "Hàm mất mát có thể dao động mạnh hoặc phân kỳ ra vô cực",
                            "Số chiều của ma trận trọng số bị thay đổi",
                        ],
                        "correct_index": 2,
                        "explanation": "Learning rate quá lớn khiến bước nhảy vượt qua đáy thung lũng sang bờ dốc cao hơn.",
                    },
                    {
                        "id": "q4",
                        "question": "(Bài 1.4) Tại sao cần trừ đi max(z) trước khi tính exp(z) trong hàm Softmax?",
                        "options": [
                            "Để tăng tốc độ tính tích phân",
                            "Để tránh hiện tượng tràn số (overflow) gây ra NaN mà vẫn giữ nguyên kết quả xác suất",
                            "Để biến đổi tất cả giá trị đầu ra thành số âm",
                            "Để giảm số chiều của vector logits",
                        ],
                        "correct_index": 1,
                        "explanation": "Vì e^(z - c) / sum(e^(z - c)) = e^z / sum(e^z), trừ max(z) giúp số mũ lớn nhất bằng 0 nên không bị tràn số float64.",
                    },
                ],
            },
        },
        {
            "slug": "supervised-ml-and-evaluation",
            "title": "Khóa 2: Học máy Có giám sát & Đánh giá Mô hình",
            "description": "Đi sâu vào Hồi quy Tuyến tính (Nghiệm đóng), xử lý Overfitting với Ridge/Lasso, phân loại bằng Logistic Regression và chống Data Leakage trên dữ liệu thực tế.",
            "level": "intermediate",
            "category": "Học máy Có giám sát",
            "skill_domain": "supervised_ml",
            "thumbnail_color": "from-emerald-500 to-teal-600",
            "estimated_hours": 3,
            "order_index": 2,
            "lessons": [
                {
                    "slug": "linear-regression-normal-equation",
                    "title": "Bài 2.1: Hồi quy Tuyến tính & Nghiệm đóng (Closed-Form)",
                    "duration_minutes": 20,
                    "order_index": 1,
                    "skill_domain": "supervised_ml",
                    "video_url": "/api/videos/tensorlab_linear_regression.mp4",
                    "video_title": "Video bài giảng TensorLab (Bài 2.1): Hồi quy Tuyến tính, MSE & Nghiệm đóng Closed-Form",
                    "content_md": """### 1. Trực giác dễ hiểu (Vẽ đường thẳng đại diện xu hướng)
Hãy xem video minh họa TensorLab ở trên! Khi bạn chấm lên biểu đồ các căn nhà (trục ngang là diện tích $m^2$, trục dọc là giá bán), Hồi quy Tuyến tính tìm một đường thẳng đi xuyên qua giữa đám mây điểm sao cho **tổng bình phương khoảng cách thẳng đứng** từ các điểm tới đường thẳng là nhỏ nhất.

### 2. Công thức MSE & Nghiệm giải tích (Normal Equation)
- **Hàm mất mát MSE**: $\\text{MSE} = \\frac{1}{N} \\sum_{i=1}^{N} (\\hat{y}_i - y_i)^2$.
- **Mẹo ma trận hóa**: Gắn thêm cột toàn số `1` vào bên trái ma trận $X$ thành $X_b = [\\mathbf{1}, X]$ để gộp bias $b$ vào vector $\\theta = [b; w]$. Khi cho đạo hàm MSE bằng $0$, ta giải trực tiếp ra nghiệm đóng:
  $$\\theta^* = (X_b^T X_b)^{-1} X_b^T y$$
- **Hệ số xác định $R^2$**: $R^2 = 1 - \\frac{\\sum (y_i - \\hat{y}_i)^2}{\\sum (y_i - \\bar{y})^2}$ (càng gần `1.0` mô hình giải thích càng sát dữ liệu).

### 3. Ví dụ tính tay với 3 điểm dữ liệu
Cho $x = [1, 2, 3]$ và $y = [3, 5, 7]$ (quy luật thật là $y = 2x + 1$).
Nếu chọn thử $w = 1, b = 1 \\Rightarrow \\hat{y} = [2, 3, 4]$, sai số lần lượt là $[1, 2, 3] \\Rightarrow \\text{MSE} = (1^2+2^2+3^2)/3 = 4.67$. Khi giải Normal Equation, ta thu ngay $b = 1.0, w = 2.0$ với $\\text{MSE} = 0$ chỉ trong **1 phép tính**, không cần lặp Gradient Descent!

### 4. Lỗi thường gặp & Mẹo lập trình
- Nếu hai cột đặc trưng tỷ lệ thuận với nhau (đa cộng tuyến), $X_b^T X_b$ không khả nghịch và `np.linalg.inv` sẽ báo lỗi `Singular matrix`.
- **Cách khắc phục chuẩn**: Luôn dùng `np.linalg.pinv(Xb.T @ Xb) @ Xb.T @ y` hoặc `np.linalg.lstsq(Xb, y, rcond=None)[0]`.""",
                    "code_example": """import numpy as np

df = load_dataset("housing_vn")
X = df[["area_m2", "bedrooms"]].to_numpy()
y = df["price_billion_vnd"].to_numpy()
Xb = np.c_[np.ones(len(X)), X]
theta = np.linalg.pinv(Xb.T @ Xb) @ Xb.T @ y
print("Hệ số [bias, area_m2, bedrooms]:", np.round(theta, 4))""",
                },
                {
                    "slug": "overfitting-regularization-ridge",
                    "title": "Bài 2.2: Underfitting, Overfitting & Regularization (Ridge / Lasso)",
                    "duration_minutes": 20,
                    "order_index": 2,
                    "skill_domain": "supervised_ml",
                    "video_url": "https://www.youtube.com/watch?v=XwHrUa1qArE",
                    "video_title": "[ML-CB] Chương 2.9 (Demo): Underfitting và Overfitting — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Học tủ vs Hiểu bản chất)
- **Underfitting (Chưa học tới nơi)**: Giống như dùng thước kẻ thẳng để uốn theo đường cong. Điểm trên cả tập Train lẫn tập Test đều kém.
- **Overfitting (Học vẹt / Học tủ)**: Mô hình dùng đa thức bậc cao uốn lượn đi qua chính xác $100\\%$ từng điểm nhiễu trên tập Train, nhưng khi gặp dữ liệu mới (tập Test) thì dự đoán sai bét!

### 2. Giải pháp Regularization (Phạt trọng số lớn)
Để kìm hãm mô hình không uốn lượn quá đà theo nhiễu, ta cộng thêm hình phạt vào hàm mất mát MSE:
- **Ridge Regression ($L_2$)**: $\\mathcal{L}_{\\text{Ridge}} = \\text{MSE} + \\alpha \\sum_{j=1}^D w_j^2$ (thu nhỏ đều tất cả trọng số về gần $0$, ổn định khi có đa cộng tuyến).
- **Lasso Regression ($L_1$)**: $\\mathcal{L}_{\\text{Lasso}} = \\text{MSE} + \\alpha \\sum_{j=1}^D |w_j|$ (ép nhiều trọng số về **đúng bằng 0**, tự động chọn lọc đặc trưng quan trọng).

### 3. Ví dụ nhận diện nhanh từ bảng điểm
| Tình huống | Train Score | Test Score | Chẩn đoán & Cách xử lý |
| :--- | :--- | :--- | :--- |
| Underfitting | Thấp (vd $R^2 = 0.45$) | Thấp ($0.42$) | Thêm đặc trưng, tăng độ phức tạp mô hình |
| Vừa khớp (Good fit) | Cao ($0.91$) | Cao ($0.89$) | Mô hình tổng quát tốt |
| Overfitting | Rất cao ($0.99$) | Thấp ($0.58$) | Tăng dữ liệu, dùng Ridge/Lasso hoặc giảm bậc đa thức |

### 4. Mẹo lập trình quan trọng
Trong Ridge/Lasso, nhớ **chuẩn hóa dữ liệu bằng `StandardScaler`** trước khi huấn luyện, và **không** áp dụng hình phạt regularization lên hệ số chặn `bias`.""",
                    "code_example": """import numpy as np
from sklearn.linear_model import Ridge, Lasso

X = np.array([[1.0, 2.0], [2.0, 4.1], [3.0, 5.9], [4.0, 8.2]])
y = np.array([2.1, 4.0, 6.1, 8.0])
ridge = Ridge(alpha=1.0).fit(X, y)
lasso = Lasso(alpha=0.1).fit(X, y)
print("Ridge coef:", np.round(ridge.coef_, 3))
print("Lasso coef:", np.round(lasso.coef_, 3))""",
                },
                {
                    "slug": "logistic-regression-classification",
                    "title": "Bài 2.3: Hồi quy Logistic & Hàm mất mát Cross-Entropy",
                    "duration_minutes": 25,
                    "order_index": 3,
                    "skill_domain": "supervised_ml",
                    "video_url": "https://www.youtube.com/watch?v=p61oJFLoecQ",
                    "video_title": "[ML-CB] Chương 3.1: Logistic Regression (Hồi quy Logistic) — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Từ giá trị thực sang Xác suất Đậu/Rớt)
Dù mang tên "Hồi quy", **Logistic Regression** thực chất dùng cho bài toán **Phân loại nhị phân** (ví dụ: Email Spam hay Không Spam, Khách hàng Rời bỏ hay Ở lại).

Nếu dùng thẳng đường thẳng $z = Xw + b$, giá trị có thể chạy tới $-100$ hoặc $+500$. Ta đẩy $z$ đi qua cổng ép chữ S (**Sigmoid**) để mọi giá trị luôn nằm gọn trong khoảng xác suất $(0, 1)$:
$$\\sigma(z) = \\frac{1}{1 + e^{-z}}$$
Nếu $\\hat{p} \\ge 0.5$ ta dự đoán lớp $1$, ngược lại lớp $0$.

### 2. Hàm mất mát Binary Cross-Entropy (Log Loss)
Ta không dùng MSE cho phân loại vì hàm này không lồi với Sigmoid. Thay vào đó, ta dùng Log Loss:
$$\\mathcal{L}(w, b) = -\\frac{1}{N} \\sum_{i=1}^N \\left[ y_i \\log(\\hat{p}_i) + (1 - y_i) \\log(1 - \\hat{p}_i) \\right]$$
Đạo hàm của nó có dạng cực kỳ gọn đẹp:
$$\\nabla_w \\mathcal{L} = \\frac{1}{N} X^T (\\hat{p} - y), \\quad \\nabla_b \\mathcal{L} = \\frac{1}{N} \\sum_{i=1}^N (\\hat{p}_i - y_i)$$

### 3. Ví dụ tính tay (Phạt nặng khi đoán tự tin sai)
Giả sử nhãn thật $y = 1$:
- Nếu mô hình dự đoán $\\hat{p} = 0.9$ (đúng và tự tin) -> Loss $= -\\ln(0.9) \\approx 0.105$ (rất nhỏ).
- Nếu mô hình dự đoán $\\hat{p} = 0.01$ (sai mà còn tự tin!) -> Loss $= -\\ln(0.01) \\approx 4.605$ (phạt cực nặng!).

### 4. Lỗi thường gặp khi lập trình
Luôn chặn khoảng xác suất bằng `p = np.clip(p, 1e-15, 1 - 1e-15)` trước khi gọi `np.log(p)` để tránh `log(0) = -inf` gây ra `NaN`.""",
                    "code_example": """import numpy as np

z = np.linspace(-6, 6, 7)
sig = 1 / (1 + np.exp(-z))
for zi, si in zip(z, sig):
    print(f"z = {zi:5.1f} -> xác suất Sigmoid = {si:.4f}")""",
                },
                {
                    "slug": "data-pipeline-and-evaluation-metrics",
                    "title": "Bài 2.4: Pipeline Học máy, Confusion Matrix & F1-Score",
                    "duration_minutes": 25,
                    "order_index": 4,
                    "skill_domain": "evaluation",
                    "video_url": "https://www.youtube.com/watch?v=N7T29yPntGQ",
                    "video_title": "[ML-CB] Chương 1.2: Pipeline cơ bản trong một bài toán Machine Learning — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Cái bẫy Accuracy 99%)
Giả sử ngân hàng có $1{,}000$ giao dịch, trong đó chỉ $10$ giao dịch gian lận ($1\\%$). Một mô hình "lười biếng" luôn đoán mọi giao dịch đều hợp lệ vẫn đạt **99% Accuracy**, nhưng lại bỏ sót $100\\%$ kẻ gian! Vì thế, với dữ liệu mất cân bằng lớp, ta phải nhìn vào **Precision**, **Recall** và **F1-Score**.

### 2. Ý nghĩa 3 chỉ số cốt lõi
- **Precision** $= \\frac{TP}{TP + FP}$: *"Khi mô hình báo gian lận, có bao nhiêu % là đúng thật?"* (Tránh báo động giả).
- **Recall** $= \\frac{TP}{TP + FN}$: *"Trong tất cả kẻ gian thực tế, mô hình bắt sót hay bắt được bao nhiêu %?"* (Tránh bỏ lọt).
- **F1-Score** $= 2 \\cdot \\frac{\\text{Precision} \\cdot \\text{Recall}}{\\text{Precision} + \\text{Recall}}$: Trung bình điều hòa cân bằng cả hai chỉ số.

### 3. Ví dụ tính tay Confusion Matrix
Giả sử kiểm thử $8$ khách hàng, kết quả `TP=3, FP=1, FN=1, TN=3`:
- $\\text{Precision} = 3 / (3 + 1) = 0.75$
- $\\text{Recall} = 3 / (3 + 1) = 0.75$
- $\\text{F1-Score} = 2 \\times (0.75 \\times 0.75) / (0.75 + 0.75) = 0.75$

### 4. Lỗi nghiêm trọng nhất: Data Leakage (Rò rỉ dữ liệu)
Tuyệt đối **không bao giờ** chạy `StandardScaler().fit_transform(X)` trên toàn bộ tập dữ liệu rồi mới gọi `train_test_split`! Làm vậy tức là mô hình đã "nhìn trộm" giá trị trung bình của tập Test. Luôn chia tập Train/Test trước hoặc đặt tất cả vào `sklearn.pipeline.Pipeline`.""",
                    "code_example": """from sklearn.metrics import classification_report
y_true = [1, 0, 1, 1, 0, 0, 1, 0]
y_pred = [1, 0, 0, 1, 0, 1, 1, 0]
print(classification_report(y_true, y_pred, digits=3))""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra Khóa 2: Học máy Có giám sát & Đánh giá",
                "skill_domain": "supervised_ml",
                "questions": [
                    {
                        "id": "q1",
                        "question": "(Bài 2.1) Vì sao khi lập trình Normal Equation cho Hồi quy Tuyến tính nên dùng np.linalg.pinv thay vì np.linalg.inv?",
                        "options": [
                            "Vì np.linalg.pinv hoạt động an toàn ngay cả khi X^T X suy biến do các cột đa cộng tuyến",
                            "Vì np.linalg.inv chỉ dùng được cho phân loại nhị phân",
                            "Vì np.linalg.pinv tự động chuẩn hóa nhãn y về [0, 1]",
                            "Vì Normal Equation không tính được nếu có bias",
                        ],
                        "correct_index": 0,
                        "explanation": "Giả nghịch đảo Moore-Penrose (pinv) tránh lỗi Singular Matrix khi các đặc trưng phụ thuộc tuyến tính.",
                    },
                    {
                        "id": "q2",
                        "question": "(Bài 2.2) Điểm khác biệt thực tế giữa Ridge (L2) và Lasso (L1) là gì?",
                        "options": [
                            "Ridge tự động xóa bỏ toàn bộ dữ liệu test",
                            "Lasso có xu hướng ép nhiều trọng số về đúng 0 (chọn lọc đặc trưng), còn Ridge thu nhỏ đều các trọng số",
                            "Ridge làm tăng Overfitting còn Lasso làm tăng độ lệch bias về vô cực",
                            "Lasso chỉ áp dụng được cho bài toán phân cụm K-Means",
                        ],
                        "correct_index": 1,
                        "explanation": "Chuẩn L1 tạo nghiệm thưa (sparse weights) đưa các đặc trưng nhiễu về đúng 0.",
                    },
                    {
                        "id": "q3",
                        "question": "(Bài 2.3) Tại sao cần clip xác suất dự đoán vào [1e-15, 1 - 1e-15] khi tính Binary Cross-Entropy?",
                        "options": [
                            "Để tăng độ chính xác của Accuracy",
                            "Để tránh log(0) sinh ra -inf hoặc NaN",
                            "Để chuyển nhãn nhị phân sang đa lớp",
                            "Để giảm thời gian chia train/test",
                        ],
                        "correct_index": 1,
                        "explanation": "Hàm log(0) không xác định (-inf). Clipping đảm bảo giá trị luôn nằm trong miền dương an toàn.",
                    },
                    {
                        "id": "q4",
                        "question": "(Bài 2.4) Hành động nào gây ra lỗi rò rỉ dữ liệu (Data Leakage) trong quy trình ML?",
                        "options": [
                            "Dùng StandardScaler().fit_transform(X) trên toàn bộ dữ liệu trước khi gọi train_test_split",
                            "Đặt StandardScaler bên trong sklearn.pipeline.Pipeline",
                            "Dùng random_state cố định khi chia tập train/test",
                            "Tính F1-Score trên tập test độc lập",
                        ],
                        "correct_index": 0,
                        "explanation": "Chuẩn hóa toàn bộ tập dữ liệu trước khi tách làm thông tin mean và std của tập test rò rỉ vào lúc huấn luyện.",
                    },
                ],
            },
        },
        {
            "slug": "unsupervised-learning-discovery",
            "title": "Khóa 3: Học không giám sát & Khai phá Dữ liệu",
            "description": "Phân biệt Học có giám sát với Không giám sát, cài đặt phân cụm K-Means, nén chiều dữ liệu PCA và đánh giá chất lượng cụm bằng Elbow & Silhouette.",
            "level": "intermediate",
            "category": "Học không giám sát",
            "skill_domain": "unsupervised_ml",
            "thumbnail_color": "from-violet-500 to-purple-600",
            "estimated_hours": 2,
            "order_index": 3,
            "lessons": [
                {
                    "slug": "kmeans-clustering-intuition",
                    "title": "Bài 3.1: Phân biệt Supervised vs Unsupervised & Phân cụm K-Means",
                    "duration_minutes": 20,
                    "order_index": 1,
                    "skill_domain": "unsupervised_ml",
                    "video_url": "https://www.youtube.com/watch?v=oW2VGubmt_c",
                    "video_title": "[ML-CB] Chương 1.1: Phân biệt Supervised Learning với Unsupervised Learning — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Tự chia nhóm không cần nhãn)
Khác với Học có giám sát có sẵn đáp án $y$, **Học không giám sát** chỉ có dữ liệu thô $X$. Ví dụ: chuỗi siêu thị muốn chia $10{,}000$ khách hàng thành $5$ nhóm thói quen chi tiêu (khách VIP, khách tiết kiệm, khách săn sale...) mà chưa hề có nhãn phân loại sẵn.

### 2. Thuật toán K-Means gồm 2 bước lặp (EM)
K-Means cố gắng cực tiểu hóa tổng bình phương khoảng cách tới tâm cụm (Inertia / WCSS):
$$J = \\sum_{k=1}^{K} \\sum_{x_i \\in C_k} \\|x_i - \\mu_k\\|_2^2$$
1. **Bước Gán cụm (Assignment)**: Mỗi điểm chọn tâm cụm $\\mu_k$ gần mình nhất theo khoảng cách Euclidean.
2. **Bước Cập nhật tâm (Update)**: Tâm cụm mới $\\mu_k$ dời về vị trí **trung bình cộng** của tất cả điểm vừa được gán vào cụm $k$.

### 3. Ví dụ tính tay 1 vòng lặp
Giả sử có 3 điểm 1D `[1, 2, 10]` và khởi tạo $2$ tâm cụm $\\mu_1 = 0, \\mu_2 = 8$:
- Điểm `1` và `2` gần $\\mu_1 = 0$ hơn -> Cụm 1 = `{1, 2}`. Điểm `10` gần $\\mu_2 = 8$ hơn -> Cụm 2 = `{10}`.
- Cập nhật tâm mới: $\\mu_1 = (1 + 2)/2 = 1.5$, $\\mu_2 = 10$. Sang vòng 2 tâm cụm không đổi nữa -> Hội tụ!

### 4. Lỗi thường gặp & Mẹo lập trình
- K-Means rất nhạy với đơn vị đo! Nếu cột `thu_nhap` từ `15` đến `150` triệu còn `tuoi` từ `18` đến `70`, khoảng cách sẽ bị cột lớn áp đảo -> **Nhớ chuẩn hóa Z-score trước khi chạy K-Means**.""",
                    "code_example": """import numpy as np
df = load_dataset("mall_customers")
print("Kích thước dữ liệu khách hàng:", df.shape)
print(df.describe().round(2))""",
                },
                {
                    "slug": "pca-eigen-decomposition",
                    "title": "Bài 3.2: Giảm chiều dữ liệu với PCA & Ma trận Hiệp phương sai",
                    "duration_minutes": 25,
                    "order_index": 2,
                    "skill_domain": "unsupervised_ml",
                    "video_url": "https://www.youtube.com/watch?v=6N8XYvi5BuM",
                    "video_title": "[ML-CB] Chương 2.2: Ôn lại Đại số Tuyến tính Cơ bản (Ma trận & Vector) — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Chụp ảnh vật thể 3D giữ nhiều chi tiết nhất)
Khi chụp ảnh một chiếc ấm trà 3D xuống mặt phẳng 2D, góc chụp chính diện giúp bạn nhận ra ngay hình dáng ấm trà, còn góc chụp từ dưới đáy lên thì không. **PCA (Principal Component Analysis)** chính là thuật toán tìm "góc nhìn" mới (các trục trực giao) sao cho khi nén dữ liệu từ $100$ chiều xuống $2$ chiều, lượng thông tin (**phương sai**) giữ lại là lớn nhất!

### 2. Bốn bước cài đặt PCA chuẩn
1. **Đưa về tâm 0 (Mean Centering)**: $X_c = X - \\bar{X}$.
2. **Tính ma trận hiệp phương sai**: $\\Sigma = \\frac{1}{N-1} X_c^T X_c$ (cho biết các cặp cột biến thiên cùng chiều hay ngược chiều).
3. **Phân rã trị riêng**: Tìm trị riêng $\\lambda_i$ và vector riêng $v_i$, sắp xếp **giảm dần** theo $\\lambda_i$.
4. **Chiếu dữ liệu**: Giữ lại $k$ vector riêng đầu tiên $W_k \\in \\mathbb{R}^{D \\times k}$, thu được tọa độ nén $Z = X_c W_k$.

### 3. Ý nghĩa Tỷ lệ phương sai giải thích
$$\\text{Explained Variance Ratio}_i = \\frac{\\lambda_i}{\\sum_j \\lambda_j}$$
Nếu $2$ thành phần đầu chiếm tổng $\\ge 90\\%$ phương sai, bạn có thể yên tâm nén dữ liệu xuống $2$ chiều để vẽ biểu đồ trực quan hoặc huấn luyện mô hình nhanh hơn gấp bội!

### 4. Lỗi thường gặp trong NumPy
Hàm `np.linalg.eigh(cov)` trả về trị riêng theo thứ tự **tăng dần** (`nhỏ nhất -> lớn nhất`), nên bạn **bắt buộc phải đảo ngược thứ tự** bằng `idx = np.argsort(eigvals)[::-1]` trước khi lấy `k` vector đầu tiên!""",
                    "code_example": """import numpy as np
X = np.random.default_rng(0).normal(size=(50, 4))
Xc = X - X.mean(axis=0)
cov = np.cov(Xc, rowvar=False)
eigvals, eigvecs = np.linalg.eigh(cov)
idx = np.argsort(eigvals)[::-1]
eigvals = eigvals[idx]
print("Tỷ lệ phương sai giữ lại:", np.round(eigvals / eigvals.sum(), 3))""",
                },
                {
                    "slug": "evaluating-unsupervised-models",
                    "title": "Bài 3.3: Chọn số cụm K tối ưu (Elbow, Silhouette) & Vector hóa",
                    "duration_minutes": 15,
                    "order_index": 3,
                    "skill_domain": "unsupervised_ml",
                    "video_url": "https://www.youtube.com/watch?v=l-SV-CuTi6c",
                    "video_title": "[ML-CB] Chương 2.6.4 (Code): Tối ưu hóa bằng Vector hóa — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Khi nào $K = 3$, khi nào $K = 5$?)
Trong Học không giám sát không có nhãn đúng để tính Accuracy. Nếu cứ tăng $K$ lên bằng số điểm dữ liệu $N$, sai số Inertia sẽ giảm về $0$ nhưng vô nghĩa vì mỗi người thành một cụm riêng. Ta cần tìm điểm cân bằng tối ưu.

### 2. Hai phương pháp đánh giá cụm phổ biến
- **Phương pháp Khuỷu tay (Elbow Method)**: Chạy K-Means với $K = 1, 2, \\dots, 10$ và vẽ đồ thị Inertia. Nơi đường cong gập góc mạnh nhất rồi đi ngang chính là $K$ hợp lý.
- **Hệ số Silhouette Score** $\\in [-1, 1]$: Đo khoảng cách trung bình tới cùng cụm ($a$) so với cụm hàng xóm gần nhất ($b$):
  $$s = \\frac{b - a}{\\max(a, b)}$$
  Giá trị gần `+1` chứng tỏ các cụm tách bạch rõ ràng; gần `0` là cụm chồng lấn; âm nghĩa là gán nhầm cụm.

### 3. Vector hóa tính khoảng cách cực nhanh bằng Broadcasting
Thay vì viết 2 vòng lặp `for` tính khoảng cách giữa $N$ điểm $X$ `(N, D)` và $K$ tâm cụm `C` `(K, D)`, chỉ cần mở rộng chiều:
`dists = np.linalg.norm(X[:, None, :] - C[None, :, :], axis=2)`
Kết quả trả về ma trận khoảng cách `(N, K)` nhanh hơn hàng chục lần!""",
                    "code_example": """import numpy as np
X = np.array([[0.0, 0.0], [1.0, 1.0], [10.0, 10.0]])
centroids = np.array([[0.5, 0.5], [9.0, 9.0]])
dists = np.linalg.norm(X[:, None, :] - centroids[None, :, :], axis=2)
print("Khoảng cách tới từng tâm:\\n", np.round(dists, 2))
print("Nhãn cụm gần nhất:", np.argmin(dists, axis=1))""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra Khóa 3: Học không giám sát",
                "skill_domain": "unsupervised_ml",
                "questions": [
                    {
                        "id": "q1",
                        "question": "(Bài 3.1) Trong K-Means, bước cập nhật tâm cụm thực hiện phép tính gì?",
                        "options": [
                            "Tìm trung vị của tất cả điểm trên toàn tập dữ liệu",
                            "Tính trung bình cộng (mean) tọa độ các điểm đang được gán vào cụm đó",
                            "Chọn điểm xa nhất làm tâm mới",
                            "Tính tích có hướng các vector",
                        ],
                        "correct_index": 1,
                        "explanation": "Trung bình cộng là điểm cực tiểu hóa tổng bình phương khoảng cách Euclidean trong cụm.",
                    },
                    {
                        "id": "q2",
                        "question": "(Bài 3.2) Trước khi tính ma trận hiệp phương sai trong PCA, bước bắt buộc đầu tiên là gì?",
                        "options": [
                            "Áp dụng hàm Softmax lên từng hàng",
                            "Trừ giá trị trung bình của từng đặc trưng (mean centering)",
                            "Nhân tất cả phần tử với -1",
                            "Loại bỏ 50% số hàng dữ liệu",
                        ],
                        "correct_index": 1,
                        "explanation": "PCA yêu cầu dữ liệu được đưa về tâm 0 (X - mean) trước khi phân rã phương sai.",
                    },
                    {
                        "id": "q3",
                        "question": "(Bài 3.3) Hệ số Silhouette Score càng gần +1 cho thấy điều gì?",
                        "options": [
                            "Các cụm gắn kết chặt chẽ bên trong và tách biệt rõ với cụm khác",
                            "Các cụm chồng lấn lên nhau hoàn toàn",
                            "Mọi điểm dữ liệu đều bị gán nhầm cụm",
                            "Thuật toán chưa hội tụ sau 1 vòng lặp",
                        ],
                        "correct_index": 0,
                        "explanation": "Silhouette gần +1 nghĩa là khoảng cách trong cụm nhỏ hơn nhiều so với khoảng cách tới cụm lân cận.",
                    },
                ],
            },
        },
        {
            "slug": "neural-networks-and-transformers",
            "title": "Khóa 4: Mạng Nơ-ron Sâu & Kiến trúc Transformer",
            "description": "Đi từ Mạng Nơ-ron đa tầng (MLP), hàm kích hoạt ReLU và Lan truyền ngược (Backprop) đến cơ chế Attention và Skip Connection trong Transformer/ResNet.",
            "level": "advanced",
            "category": "Deep Learning",
            "skill_domain": "deep_learning",
            "thumbnail_color": "from-amber-500 to-rose-600",
            "estimated_hours": 3,
            "order_index": 4,
            "lessons": [
                {
                    "slug": "activation-relu-and-backprop",
                    "title": "Bài 4.1: Mạng Nơ-ron Cơ bản, ReLU & Lan truyền ngược",
                    "duration_minutes": 25,
                    "order_index": 1,
                    "skill_domain": "deep_learning",
                    "video_url": "https://www.youtube.com/watch?v=o6wg6QSn__g",
                    "video_title": "[ML-CB] Chương 5.1: Neural Network (Mạng Nơ-ron Cơ bản) — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Nhiều tầng tuyến tính gộp lại vẫn chỉ là đường thẳng)
Nếu chỉ xếp chồng 10 tầng nhân ma trận tuyến tính $W_2(W_1 x)$ mà không có hàm kích hoạt phi tuyến, kết quả vẫn suy biến thành **một tầng tuyến tính duy nhất** $(W_2 W_1) x$ và không thể học đường cong phức tạp! Hàm kích hoạt **ReLU** đóng vai trò như "van đóng mở tín hiệu" tạo ra tính phi tuyến cực kỳ đơn giản nhưng hiệu quả.

### 2. ReLU Forward & Quy tắc dây chuyền Backpropagation
- **Lan truyền thẳng (Forward)**: $\\text{ReLU}(x) = \\max(0, x)$.
- **Lan truyền ngược (Backward)**: Đạo hàm của ReLU bằng `1` tại nơi $x > 0$ và bằng `0` tại nơi $x \\le 0$:
  $$\\frac{\\partial \\mathcal{L}}{\\partial x} = \\frac{\\partial \\mathcal{L}}{\\partial y} \\odot \\mathbb{I}(x > 0)$$
- **Cross-Entropy đa lớp**: $\\mathcal{L} = -\\frac{1}{N} \\sum_{i=1}^{N} \\log(P_{i, y_i} + \\epsilon)$.

### 3. Ví dụ tính tay luồng gradient qua ReLU
Giả sử đầu vào $x = [-2.0, 0.5, 3.0]$:
- **Forward**: $y = [0.0, 0.5, 3.0]$ (giá trị âm bị chặn thành 0).
- Nếu tầng sau truyền về gradient $dy = [1.5, 2.0, -1.0]$ -> **Backward**: $dx = [0.0, 2.0, -1.0]$ (cổng nào bị đóng lúc đi xuôi thì lúc đi ngược cũng chặn gradient bằng `0`!).

### 4. Lỗi thường gặp khi tự viết Backprop
Quên lưu lại mảng đầu vào `x` lúc Forward (cache) khiến lúc Backward không biết vị trí nào `x > 0`.""",
                    "code_example": """import numpy as np
x = np.array([-2.0, 0.0, 3.5])
y = np.maximum(0, x)
dy = np.array([1.0, 1.0, 2.0])
dx = dy * (x > 0)
print("Forward y:", y)
print("Backward dx:", dx)""",
                },
                {
                    "slug": "scaled-dot-product-attention",
                    "title": "Bài 4.2: Từ MLP đến Cơ chế Scaled Dot-Product Attention",
                    "duration_minutes": 30,
                    "order_index": 2,
                    "skill_domain": "deep_learning",
                    "video_url": "https://www.youtube.com/watch?v=lA1pgMgY1eA",
                    "video_title": "[ML-CB] Chương 5.2 (Code): Cài đặt Neural Network với Keras và MNIST — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Tra cứu từ điển bằng Query - Key - Value)
Hãy hình dung bạn đang đọc câu *"Con mèo trèo lên cây vì **nó** thích ngủ trên cao"*. Để hiểu từ **"nó"** chỉ **"con mèo"**, cơ chế **Attention** biến mỗi từ thành 3 vector:
- **Query ($Q$)**: Câu hỏi *"Tôi đang cần tìm thông tin về chủ thể nào?"*
- **Key ($K$)**: Nhãn đại diện cho từng từ trong câu để so khớp với câu hỏi.
- **Value ($V$)**: Nội dung ý nghĩa thực sự sẽ được lấy ra nếu độ khớp cao.

### 2. Công thức Scaled Dot-Product Attention ("Attention Is All You Need")
$$\\text{Attention}(Q, K, V) = \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}} + M\\right) V$$

### 3. Tại sao phải chia cho $\\sqrt{d_k}$ và dùng Causal Mask $M$?
- **Ổn định phương sai**: Nếu vector $Q, K$ dài $d_k = 64$, tích vô hướng $QK^T$ có phương sai lớn gấp $64$ lần, đẩy Softmax vào vùng bão hòa gradient bằng $0$. Chia $\\sqrt{d_k}$ đưa phương sai về $1$.
- **Causal Masking (GPT)**: Khi dự đoán chữ tiếp theo, token ở vị trí $t$ **không được nhìn trộm** tương lai $t+1$. Ta cộng ma trận tam giác trên $M = -10^9$ trước Softmax để xác suất nhìn về tương lai trở thành $e^{-10^9} = 0$.

### 4. Mẹo lập trình với NumPy
Dùng `np.triu(np.ones((T, T)), k=1) * (-1e9)` để tạo Causal Mask trong 1 dòng lệnh.""",
                    "code_example": """import numpy as np
T = 4
causal_mask = np.triu(np.ones((T, T)), k=1) * (-1e9)
print("Causal Mask (0 = được nhìn, -1e9 = bị che):\\n", causal_mask)""",
                },
                {
                    "slug": "transformer-architecture-overview",
                    "title": "Bài 4.3: Residual Skip Connection, ResNet & Multi-Head Attention",
                    "duration_minutes": 20,
                    "order_index": 3,
                    "skill_domain": "deep_learning",
                    "video_url": "https://www.youtube.com/watch?v=cKiSEvuQxUQ",
                    "video_title": "[CV] Bài 4: ResNet & Skip Connection F(x) + x — Học AI Cùng Tài!",
                    "content_md": """### 1. Trực giác dễ hiểu (Đường cao tốc cho Gradient)
Khi xếp mạng sâu $50$ hay $150$ tầng (dù là CNN trong ResNet hay Transformer trong GPT), tín hiệu gradient khi truyền ngược từ cuối về đầu bị nhân liên tiếp với nhiều số nhỏ khiến nó teo dần về `0` (**Vanishing Gradient**).

Ý tưởng thiên tài trong cả **ResNet** và **Transformer** là mở thêm **đường tắt (Skip / Residual Connection)**: cho phép dữ liệu đi thẳng cộng trực tiếp vào đầu ra $y = x + \\text{Sublayer}(x)$.

### 2. Kiến trúc khối Transformer hiện đại
- **Multi-Head Attention**: Tách $Q, K, V$ thành $h$ đầu (heads) song song. Đầu 1 chú ý ngữ pháp, đầu 2 chú ý đại từ nhân xưng, đầu 3 chú ý ngữ cảnh thời gian... sau đó ghép lại (`concat`) và chiếu tuyến tính.
- **Residual + LayerNorm**: $\\text{LayerNorm}(x + \\text{Sublayer}(x))$ giữ giá trị kích hoạt ổn định qua hàng chục tầng mạng.

### 3. Mẹo kiểm tra Shape khi cài đặt Multi-Head Attention
Nếu tensor có shape `(B, T, D)` với `h` heads (`d_head = D // h`), thứ tự reshape chuẩn là:
`(B, T, D) -> reshape(B, T, h, d_head) -> transpose(0, 2, 1, 3)` để ra `(B, h, T, d_head)` trước khi nhân $Q K^T$!""",
                    "code_example": """import numpy as np
B, T, D, H = 2, 5, 16, 4
X = np.ones((B, T, D))
# Tách sang H heads có kích thước d_head = D // H = 4
Xh = X.reshape(B, T, H, D // H).transpose(0, 2, 1, 3)
print("Shape gốc:", X.shape, "-> Multi-Head:", Xh.shape)""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra Khóa 4: Mạng Nơ-ron & Transformer",
                "skill_domain": "deep_learning",
                "questions": [
                    {
                        "id": "q1",
                        "question": "(Bài 4.1) Trong lan truyền ngược (Backpropagation) qua hàm ReLU(x) = max(0, x), gradient truyền ngược về các vị trí x <= 0 bằng bao nhiêu?",
                        "options": ["Giữ nguyên bằng dy", "Bằng 0", "Bằng -1", "Nhân đôi lên 2 * dy"],
                        "correct_index": 1,
                        "explanation": "Tại các phần tử x <= 0 bị đóng cổng lúc forward, đạo hàm ReLU bằng 0 nên gradient truyền ngược cũng bị triệt tiêu về 0.",
                    },
                    {
                        "id": "q2",
                        "question": "(Bài 4.2) Trong công thức Scaled Dot-Product Attention, việc chia QK^T cho sqrt(d_k) nhằm mục đích gì?",
                        "options": [
                            "Giảm số lượng tham số cần lưu trữ",
                            "Giữ phương sai của tích vô hướng ổn định, tránh vùng bão hòa gradient của Softmax",
                            "Loại bỏ các token dừng (stop words)",
                            "Biến ma trận vuông thành ma trận đường chéo",
                        ],
                        "correct_index": 1,
                        "explanation": "Khi d_k lớn, tích vô hướng có phương sai lớn đẩy Softmax vào vùng gradient cực nhỏ. Chia sqrt(d_k) đưa phương sai về 1.",
                    },
                    {
                        "id": "q3",
                        "question": "(Bài 4.3) Đường tắt Residual Skip Connection y = x + Sublayer(x) giúp giải quyết vấn đề gì trong mạng rất sâu?",
                        "options": [
                            "Giảm hiện tượng tiêu biến gradient (Vanishing Gradient) giúp huấn luyện hàng chục đến hàng trăm tầng ổn định",
                            "Loại bỏ hoàn toàn nhu cầu dùng hàm kích hoạt",
                            "Tự động gán nhãn cho tập dữ liệu chưa có nhãn",
                            "Thay thế cơ chế Attention bằng K-Means",
                        ],
                        "correct_index": 0,
                        "explanation": "Cộng trực tiếp x vào đầu ra tạo đường truyền thẳng cho gradient trong quá trình Backpropagation.",
                    },
                ],
            },
        },
    ] + EXTRA_COURSES_DATA

    course_objs: dict[str, Course] = {}
    lesson_objs: dict[str, Lesson] = {}
    quiz_objs: dict[str, Quiz] = {}

    for c_data in courses_data:
        course = db.query(Course).filter(Course.slug == c_data["slug"]).first()
        if not course:
            course = Course(
                slug=c_data["slug"],
                title=c_data["title"],
                description=c_data["description"],
                level=c_data["level"],
                category=c_data["category"],
                skill_domain=c_data["skill_domain"],
                thumbnail_color=c_data["thumbnail_color"],
                estimated_hours=c_data["estimated_hours"],
                order_index=c_data["order_index"],
                created_by=instructor.id,
            )
            db.add(course)
            db.commit()
            db.refresh(course)
        else:
            changed_c = False
            for field in ("title", "description", "estimated_hours", "order_index"):
                if getattr(course, field) != c_data[field]:
                    setattr(course, field, c_data[field])
                    changed_c = True
            if changed_c:
                db.commit()
        course_objs[course.slug] = course

        for l_data in c_data["lessons"]:
            lesson = db.query(Lesson).filter(Lesson.slug == l_data["slug"]).first()
            if not lesson:
                lesson = Lesson(
                    course_id=course.id,
                    slug=l_data["slug"],
                    title=l_data["title"],
                    content_md=l_data["content_md"],
                    code_example=l_data["code_example"],
                    video_url=l_data.get("video_url", ""),
                    video_title=l_data.get("video_title", ""),
                    duration_minutes=l_data["duration_minutes"],
                    order_index=l_data["order_index"],
                    skill_domain=l_data["skill_domain"],
                )
                db.add(lesson)
                db.commit()
                db.refresh(lesson)
            else:
                changed_l = False
                if lesson.title != l_data["title"]:
                    lesson.title = l_data["title"]
                    changed_l = True
                if lesson.order_index != l_data["order_index"]:
                    lesson.order_index = l_data["order_index"]
                    changed_l = True
                if lesson.duration_minutes != l_data["duration_minutes"]:
                    lesson.duration_minutes = l_data["duration_minutes"]
                    changed_l = True
                if l_data.get("video_url") and lesson.video_url != l_data["video_url"]:
                    lesson.video_url = l_data["video_url"]
                    changed_l = True
                if l_data.get("video_title") and lesson.video_title != l_data["video_title"]:
                    lesson.video_title = l_data["video_title"]
                    changed_l = True
                if len(l_data["content_md"]) > len(lesson.content_md or ""):
                    lesson.content_md = l_data["content_md"]
                    changed_l = True
                if l_data.get("code_example") and len(l_data["code_example"]) > len(lesson.code_example or ""):
                    lesson.code_example = l_data["code_example"]
                    changed_l = True
                if changed_l:
                    db.commit()
            lesson_objs[lesson.slug] = lesson

        q_data = c_data["quiz"]
        existing_quizzes = db.query(Quiz).filter(Quiz.course_id == course.id).order_by(Quiz.id).all()
        if not existing_quizzes:
            quiz = Quiz(
                course_id=course.id,
                title=q_data["title"],
                skill_domain=q_data["skill_domain"],
                questions_json=json.dumps(q_data["questions"], ensure_ascii=False),
            )
            db.add(quiz)
            db.commit()
            db.refresh(quiz)
        else:
            quiz = existing_quizzes[0]
            expected_q_json = json.dumps(q_data["questions"], ensure_ascii=False)
            changed_q = False
            if quiz.title != q_data["title"]:
                quiz.title = q_data["title"]
                changed_q = True
            if quiz.questions_json != expected_q_json:
                quiz.questions_json = expected_q_json
                changed_q = True
            if changed_q:
                db.commit()
            for extra_q in existing_quizzes[1:]:
                if extra_q.title in {
                    "Kiểm tra: Nhập môn ML, Toán học & Gradient Descent",
                    "Kiểm tra: Toán học & Tối ưu hóa",
                } and not db.query(QuizAttempt).filter(QuizAttempt.quiz_id == extra_q.id).first():
                    db.delete(extra_q)
                    db.commit()
        quiz_objs[course.slug] = quiz

    # ---------------- 10 CODING PROBLEMS ----------------
    problems_data = [
        # 1. Softmax
        {
            "slug": "softmax-from-scratch",
            "title": "Hàm Softmax ổn định số học (Numerical Stability)",
            "difficulty": "beginner",
            "category": "Toán học ML",
            "skill_domain": "linear_algebra",
            "course_slug": "math-and-optimization-ml",
            "lesson_slug": "softmax-and-numerical-stability",
            "dataset_slug": None,
            "prerequisites": [],
            "xp_reward": 50,
            "order_index": 1,
            "description_md": """Viết hàm `softmax(x)` bằng NumPy chuyển đổi logits thành phân phối xác suất mà **không bị tràn số (overflow)**.

### Yêu cầu
- Hỗ trợ cả **vector 1D** có shape `(K,)` và **ma trận 2D** có shape `(N, K)` (tính softmax theo từng hàng `axis=-1`).
- Áp dụng công thức ổn định số học:
$$\\text{softmax}(x)_i = \\frac{\\exp(x_i - \\max(x))}{\\sum_j \\exp(x_j - \\max(x))}$$
- Trả về `np.ndarray` kiểu float có tổng mỗi hàng bằng `1.0`.""",
            "starter_code": """import numpy as np

def softmax(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    # Viết cài đặt của bạn ở đây
    pass
""",
            "solution_code": """import numpy as np

def softmax(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    x_shifted = x - np.max(x, axis=-1, keepdims=True)
    exp_x = np.exp(x_shifted)
    return exp_x / np.sum(exp_x, axis=-1, keepdims=True)
""",
            "hints": [
                "Sử dụng `np.max(x, axis=-1, keepdims=True)` để hoạt động đồng thời cho cả mảng 1D và 2D.",
                "Sau khi trừ max, tính `np.exp(...)` rồi chia cho `np.sum(..., axis=-1, keepdims=True)`.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm thử vector 1D cơ bản",
                    "is_hidden": False,
                    "weight": 30,
                    "code": "res = softmax(np.array([1.0, 2.0, 3.0])); assert np.allclose(res, [0.09003057, 0.24472847, 0.66524096], atol=1e-5)",
                },
                {
                    "name": "Kiểm thử batch ma trận 2D",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "res = softmax(np.array([[1.0, 1.0], [0.0, 2.0]])); assert res.shape == (2, 2); assert np.allclose(res.sum(axis=1), [1.0, 1.0])",
                },
                {
                    "name": "Kiểm thử ổn định số với giá trị cực lớn",
                    "is_hidden": True,
                    "weight": 35,
                    "code": "res = softmax(np.array([1000.0, 1001.0, 999.0])); assert not np.isnan(res).any(); assert np.isclose(res.sum(), 1.0) and res[1] > res[0] > res[2]",
                },
            ],
        },
        # 2. Gradient Descent 1D
        {
            "slug": "gradient-descent-1d",
            "title": "Thuật toán Gradient Descent 1 chiều",
            "difficulty": "beginner",
            "category": "Tối ưu hóa",
            "skill_domain": "optimization",
            "course_slug": "math-and-optimization-ml",
            "lesson_slug": "gradient-descent-intuition",
            "dataset_slug": None,
            "prerequisites": ["linear_algebra"],
            "xp_reward": 50,
            "order_index": 2,
            "description_md": """Cài đặt hàm `gradient_descent(grad_fn, x0, lr=0.1, steps=50)` để tìm cực tiểu của một hàm khả vi.

### Tham số & Giá trị trả về
- `grad_fn`: hàm nhận một số thực `x` và trả về đạo hàm $f'(x)$.
- `x0`: điểm khởi tạo ban đầu (`float`).
- `lr`: tốc độ học $\\eta$.
- `steps`: số bước cập nhật $x_{t+1} = x_t - \\eta \\cdot \\text{grad\\_fn}(x_t)$.
- **Trả về:** tuple `(x_final, history)` trong đó `x_final` là giá trị cuối cùng (`float`) và `history` là danh sách `[x0, x1, ..., x_steps]` (độ dài `steps + 1`).""",
            "starter_code": """import numpy as np

def gradient_descent(grad_fn, x0: float, lr: float = 0.1, steps: int = 50):
    x = float(x0)
    history = [x]
    # Viết vòng lặp cập nhật Gradient Descent
    return x, history
""",
            "solution_code": """import numpy as np

def gradient_descent(grad_fn, x0: float, lr: float = 0.1, steps: int = 50):
    x = float(x0)
    history = [x]
    for _ in range(steps):
        grad = float(grad_fn(x))
        x = x - lr * grad
        history.append(x)
    return x, history
""",
            "hints": [
                "Ở mỗi bước trong `range(steps)`, tính `grad = grad_fn(x)` rồi gán `x = x - lr * grad`.",
                "Nhớ append `x` mới vào `history` sau mỗi bước để `len(history) == steps + 1`.",
            ],
            "test_cases": [
                {
                    "name": "Hội tụ cực tiểu f(x) = (x - 3)^2",
                    "is_hidden": False,
                    "weight": 40,
                    "code": "xf, hist = gradient_descent(lambda x: 2*(x - 3), x0=-5.0, lr=0.1, steps=60); assert abs(xf - 3.0) < 1e-4; assert len(hist) == 61",
                },
                {
                    "name": "Kiểm tra bước đi đơn lẻ chính xác",
                    "is_hidden": False,
                    "weight": 30,
                    "code": "xf, hist = gradient_descent(lambda x: 4*x, x0=2.0, lr=0.1, steps=1); assert np.isclose(xf, 1.2) and np.allclose(hist, [2.0, 1.2])",
                },
                {
                    "name": "Kiểm thử hàm bậc 4 lồi",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "xf, hist = gradient_descent(lambda x: 4*(x + 2)**3, x0=0.0, lr=0.02, steps=300); assert abs(xf - (-2.0)) < 0.15",
                },
            ],
        },
        # 3. Linear Regression Normal Equation
        {
            "slug": "linear-regression-normal-eq",
            "title": "Hồi quy Tuyến tính bằng Normal Equation (Dữ liệu Giá nhà VN)",
            "difficulty": "beginner",
            "category": "Hồi quy",
            "skill_domain": "supervised_ml",
            "course_slug": "supervised-ml-and-evaluation",
            "lesson_slug": "linear-regression-normal-equation",
            "dataset_slug": "housing_vn",
            "prerequisites": ["linear_algebra"],
            "xp_reward": 70,
            "order_index": 3,
            "description_md": """Cài đặt thuật toán Hồi quy Tuyến tính đa biến từ đầu bằng Phương trình Chuẩn (Normal Equation) và đánh giá trên bộ dữ liệu thực tế `housing_vn`.

### Yêu cầu
Viết hai hàm:
1. `fit_linear_regression(X, y)`: nhận ma trận đặc trưng `X` shape `(N, D)` và vector mục tiêu `y` shape `(N,)`. Trả về `(w, b)` với `w` shape `(D,)` và `b` là `float`.
   Công thức: ghép cột toàn số `1` vào `X` để tạo $X_b$, sau đó $\\theta = (X_b^T X_b)^+ X_b^T y$.
2. `predict_linear(X, w, b)`: trả về $\\hat{y} = Xw + b$ có shape `(N,)`.

Bạn có thể gọi `load_dataset("housing_vn")` để thử nghiệm trực quan hóa giá dự đoán vs giá thực tế!""",
            "starter_code": """import numpy as np

def fit_linear_regression(X: np.ndarray, y: np.ndarray):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    # Gợi ý: ghép cột np.ones((X.shape[0], 1)) và dùng np.linalg.pinv
    pass

def predict_linear(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    return X @ w + b
""",
            "solution_code": """import numpy as np

def fit_linear_regression(X: np.ndarray, y: np.ndarray):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    ones = np.ones((X.shape[0], 1), dtype=np.float64)
    X_b = np.hstack([X, ones])
    theta = np.linalg.pinv(X_b.T @ X_b) @ X_b.T @ y
    w = theta[:-1]
    b = float(theta[-1])
    return w, b

def predict_linear(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    return X @ w + b
""",
            "hints": [
                "Dùng `np.hstack([X, np.ones((X.shape[0], 1))])` để thêm cột bias ở cuối.",
                "Dùng `np.linalg.pinv(X_b.T @ X_b) @ X_b.T @ y` hoặc `np.linalg.lstsq(X_b, y, rcond=None)[0]`.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm thử dữ liệu tuyến tính tổng hợp",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "X = np.array([[1.0, 2.0], [2.0, 1.0], [3.0, 4.0], [4.0, 3.0]]); y = 2*X[:,0] - 3*X[:,1] + 5; w, b = fit_linear_regression(X, y); assert np.allclose(w, [2.0, -3.0], atol=1e-4) and np.isclose(b, 5.0, atol=1e-4)",
                },
                {
                    "name": "Kiểm thử hàm predict_linear",
                    "is_hidden": False,
                    "weight": 25,
                    "code": "preds = predict_linear(np.array([[2.0, 1.0]]), np.array([3.0, -1.0]), 2.5); assert np.allclose(preds, [7.5])",
                },
                {
                    "name": "Đánh giá R² trên dữ liệu thực tế housing_vn",
                    "is_hidden": True,
                    "weight": 40,
                    "code": "df = load_dataset('housing_vn'); X = df[['area_m2','bedrooms','bathrooms','distance_center_km','age_years']].values; y = df['price_billion_vnd'].values; w, b = fit_linear_regression(X, y); pred = predict_linear(X, w, b); r2 = 1 - np.sum((y - pred)**2)/np.sum((y - y.mean())**2); log_metrics({'r2': round(float(r2), 4)}); assert r2 >= 0.75",
                },
            ],
        },
        # 4. Logistic Regression from scratch
        {
            "slug": "logistic-regression-scratch",
            "title": "Hồi quy Logistic & Cross-Entropy từ đầu",
            "difficulty": "intermediate",
            "category": "Phân loại",
            "skill_domain": "supervised_ml",
            "course_slug": "supervised-ml-and-evaluation",
            "lesson_slug": "logistic-regression-classification",
            "dataset_slug": None,
            "prerequisites": ["linear_algebra", "optimization"],
            "xp_reward": 80,
            "order_index": 4,
            "description_md": """Xây dựng trọn vẹn bộ phân loại **Logistic Regression** bằng Gradient Descent thuần NumPy.

### Yêu cầu cài đặt 3 hàm
1. `sigmoid(z)`: $\\sigma(z) = \\frac{1}{1 + e^{-z}}$ (giới hạn `np.clip(z, -500, 500)` để chống tràn số).
2. `binary_cross_entropy(y_true, y_pred)`: tính Binary Cross-Entropy trung bình (nhớ clip `y_pred` trong `[1e-15, 1 - 1e-15]`).
3. `train_logistic_regression(X, y, lr=0.1, epochs=300)`:
   - Khởi tạo `w = np.zeros(X.shape[1])`, `b = 0.0`.
   - Cập nhật theo gradient chuẩn $\\nabla_w = \\frac{1}{N} X^T (\\hat{p} - y)$ và $\\nabla_b = \\frac{1}{N}\\sum(\\hat{p} - y)$.
   - Trả về `(w, b, loss_history)`.""",
            "starter_code": """import numpy as np

def sigmoid(z):
    # Viết hàm sigmoid
    pass

def binary_cross_entropy(y_true, y_pred):
    # Viết hàm Binary Cross-Entropy
    pass

def train_logistic_regression(X, y, lr=0.1, epochs=300):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    w = np.zeros(X.shape[1], dtype=np.float64)
    b = 0.0
    loss_history = []
    # Huấn luyện vòng lặp epochs
    return w, b, loss_history
""",
            "solution_code": """import numpy as np

def sigmoid(z):
    z = np.clip(np.asarray(z, dtype=np.float64), -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(-z))

def binary_cross_entropy(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=np.float64)
    eps = 1e-15
    y_pred = np.clip(np.asarray(y_pred, dtype=np.float64), eps, 1.0 - eps)
    return float(-np.mean(y_true * np.log(y_pred) + (1.0 - y_true) * np.log(1.0 - y_pred)))

def train_logistic_regression(X, y, lr=0.1, epochs=300):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = X.shape[0]
    w = np.zeros(X.shape[1], dtype=np.float64)
    b = 0.0
    loss_history = []
    for _ in range(epochs):
        p = sigmoid(X @ w + b)
        loss = binary_cross_entropy(y, p)
        loss_history.append(loss)
        err = p - y
        dw = (X.T @ err) / n
        db = float(np.mean(err))
        w -= lr * dw
        b -= lr * db
    return w, b, loss_history
""",
            "hints": [
                "Dùng `np.clip(z, -500, 500)` trong `sigmoid` để xử lý các giá trị âm/dương cực lớn.",
                "Kiểm tra kích thước: `X` là `(N, D)`, `p - y` là `(N,)`, nên `(X.T @ (p - y)) / N` có shape `(D,)`.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm thử hàm sigmoid tại 0 và giá trị biên",
                    "is_hidden": False,
                    "weight": 20,
                    "code": "assert np.isclose(sigmoid(0.0), 0.5); assert sigmoid(1000.0) > 0.999 and sigmoid(-1000.0) < 0.001",
                },
                {
                    "name": "Kiểm thử Binary Cross-Entropy",
                    "is_hidden": False,
                    "weight": 20,
                    "code": "loss = binary_cross_entropy(np.array([1, 0]), np.array([0.9, 0.1])); assert np.isclose(loss, -np.log(0.9), atol=1e-5)",
                },
                {
                    "name": "Huấn luyện hội tụ & tách lớp tuyến tính",
                    "is_hidden": False,
                    "weight": 30,
                    "code": "rng = np.random.default_rng(7); X0 = rng.normal(-2, 0.6, (40, 2)); X1 = rng.normal(2, 0.6, (40, 2)); X = np.vstack([X0, X1]); y = np.array([0]*40 + [1]*40); w, b, hist = train_logistic_regression(X, y, lr=0.2, epochs=200); assert len(hist) == 200 and hist[-1] < hist[0]; acc = np.mean((sigmoid(X @ w + b) >= 0.5) == y); assert acc >= 0.95",
                },
                {
                    "name": "Kiểm thử ẩn ổn định log(0) và độ chính xác phân loại",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "loss_edge = binary_cross_entropy(np.array([1, 0]), np.array([1.0, 0.0])); assert np.isfinite(loss_edge) and loss_edge < 1e-6",
                },
            ],
        },
        # 5. KNN Iris Classifier
        {
            "slug": "knn-iris-classifier",
            "title": "Phân loại Hoa Iris với Pipeline & K-Nearest Neighbors",
            "difficulty": "beginner",
            "category": "Phân loại",
            "skill_domain": "supervised_ml",
            "course_slug": "supervised-ml-and-evaluation",
            "lesson_slug": "data-pipeline-and-evaluation-metrics",
            "dataset_slug": "iris_flowers",
            "prerequisites": ["linear_algebra"],
            "xp_reward": 60,
            "order_index": 5,
            "description_md": """Sử dụng bộ dữ liệu `iris_flowers` thực tế để xây dựng mô hình phân loại 3 loài hoa bằng Scikit-learn.

### Yêu cầu
Viết hàm `train_and_evaluate_iris()` thực hiện:
1. Tải dữ liệu qua `df = load_dataset("iris_flowers")`.
2. Chia tập train/test (gợi ý `test_size=0.25, random_state=42, stratify=y`).
3. Tạo `Pipeline` gồm `StandardScaler()` và `KNeighborsClassifier(n_neighbors=5)`.
4. Huấn luyện trên tập train, dự đoán trên tập test, gọi `log_metrics({"accuracy": ..., "confusion_matrix": cm.tolist()})`.
5. **Trả về** `(accuracy, confusion_matrix)` với `accuracy` là `float` và `confusion_matrix` là mảng 2D shape `(3, 3)`.""",
            "starter_code": """import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, confusion_matrix

def train_and_evaluate_iris():
    df = load_dataset("iris_flowers")
    # Viết pipeline huấn luyện và đánh giá ở đây
    pass
""",
            "solution_code": """import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, confusion_matrix

def train_and_evaluate_iris():
    df = load_dataset("iris_flowers")
    X = df[["sepal_length", "sepal_width", "petal_length", "petal_width"]].values
    y = df["species"].values
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("knn", KNeighborsClassifier(n_neighbors=5)),
    ])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    acc = float(accuracy_score(y_test, y_pred))
    cm = confusion_matrix(y_test, y_pred)
    log_metrics({
        "accuracy": round(acc, 4),
        "confusion_matrix": cm.tolist(),
        "labels": ["setosa", "versicolor", "virginica"],
    })
    return acc, cm
""",
            "hints": [
                "Dùng `df['species'].values` làm nhãn `y` và 4 cột số còn lại làm `X`.",
                "Kết hợp `StandardScaler()` + `KNeighborsClassifier(n_neighbors=5)` trong `Pipeline`.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm tra kiểu dữ liệu và kích thước Confusion Matrix",
                    "is_hidden": False,
                    "weight": 40,
                    "code": "acc, cm = train_and_evaluate_iris(); cm = np.asarray(cm); assert isinstance(acc, float); assert cm.shape == (3, 3)",
                },
                {
                    "name": "Độ chính xác Accuracy >= 90%",
                    "is_hidden": False,
                    "weight": 30,
                    "code": "acc, cm = train_and_evaluate_iris(); assert acc >= 0.90, f'Accuracy quá thấp: {acc}'",
                },
                {
                    "name": "Kiểm tra tính nhất quán giữa tổng Confusion Matrix và Accuracy",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "acc, cm = train_and_evaluate_iris(); cm = np.asarray(cm); assert np.isclose(np.trace(cm) / np.sum(cm), acc, atol=1e-6)",
                },
            ],
        },
        # 6. Customer Churn Pipeline
        {
            "slug": "churn-ml-pipeline",
            "title": "Pipeline Dự báo Khách hàng Rời bỏ (Customer Churn)",
            "difficulty": "intermediate",
            "category": "Kỹ thuật Dữ liệu & Đánh giá",
            "skill_domain": "evaluation",
            "course_slug": "supervised-ml-and-evaluation",
            "lesson_slug": "data-pipeline-and-evaluation-metrics",
            "dataset_slug": "customer_churn",
            "prerequisites": ["supervised_ml"],
            "xp_reward": 90,
            "order_index": 6,
            "description_md": """Xây dựng quy trình End-to-End xử lý dữ liệu hỗn hợp (số + phân loại) cho bài toán dự báo khách hàng rời bỏ trên tập `customer_churn`.

### Yêu cầu
Viết hàm `build_churn_model()` thực hiện:
1. Tải dữ liệu `load_dataset("customer_churn")` gồm các cột số (`tenure_months`, `monthly_fee`, `support_calls`, `usage_gb`) và cột phân loại (`contract_type`), nhãn mục tiêu `churn`.
2. Chia train/test (`test_size=0.25, random_state=42, stratify=y`).
3. Sử dụng `ColumnTransformer` (`StandardScaler` cho cột số, `OneHotEncoder(handle_unknown="ignore")` cho `contract_type`) kết hợp bộ phân loại (ví dụ `RandomForestClassifier` hoặc `LogisticRegression`).
4. **Trả về** `dict` chứa các khóa: `"accuracy"`, `"precision"`, `"recall"`, `"f1"`, `"confusion_matrix"`. Yêu cầu đạt `f1 >= 0.72` trên tập test.""",
            "starter_code": """from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def build_churn_model() -> dict:
    df = load_dataset("customer_churn")
    # Xây dựng ColumnTransformer + Pipeline ở đây
    pass
""",
            "solution_code": """from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def build_churn_model() -> dict:
    df = load_dataset("customer_churn")
    num_cols = ["tenure_months", "monthly_fee", "support_calls", "usage_gb"]
    cat_cols = ["contract_type"]
    X = df[num_cols + cat_cols]
    y = df["churn"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])
    clf = Pipeline([
        ("pre", pre),
        ("model", LogisticRegression(max_iter=500, random_state=42)),
    ])
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)
    result = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "labels": ["Ở lại (0)", "Rời bỏ (1)"],
    }
    log_metrics(result)
    return result
""",
            "hints": [
                "Dùng `ColumnTransformer` để tách riêng `StandardScaler` cho 4 cột số và `OneHotEncoder` cho `contract_type`.",
                "`LogisticRegression` hoặc `RandomForestClassifier` đều đạt F1 rất tốt trên tập dữ liệu này.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm tra cấu trúc dict trả về đầy đủ metrics",
                    "is_hidden": False,
                    "weight": 30,
                    "code": "res = build_churn_model(); assert isinstance(res, dict); assert all(k in res for k in ['accuracy','precision','recall','f1','confusion_matrix'])",
                },
                {
                    "name": "Kiểm tra chất lượng mô hình F1 >= 0.72",
                    "is_hidden": False,
                    "weight": 40,
                    "code": "res = build_churn_model(); assert res['f1'] >= 0.72, f\"F1={res['f1']} chưa đạt 0.72\"",
                },
                {
                    "name": "Kiểm tra Confusion Matrix 2x2 hợp lệ",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "import numpy as np; res = build_churn_model(); cm = np.asarray(res['confusion_matrix']); assert cm.shape == (2, 2) and cm.sum() == 60",
                },
            ],
        },
        # 7. K-Means from scratch
        {
            "slug": "kmeans-from-scratch",
            "title": "Thuật toán Phân cụm K-Means từ đầu",
            "difficulty": "intermediate",
            "category": "Phân cụm",
            "skill_domain": "unsupervised_ml",
            "course_slug": "unsupervised-learning-discovery",
            "lesson_slug": "kmeans-clustering-intuition",
            "dataset_slug": "mall_customers",
            "prerequisites": ["linear_algebra"],
            "xp_reward": 80,
            "order_index": 7,
            "description_md": """Cài đặt thuật toán phân cụm **K-Means** hoàn toàn bằng NumPy (không dùng `sklearn.cluster.KMeans`).

### Yêu cầu
Viết hàm `kmeans(X, k, max_iters=100, seed=42)`:
- Chọn ngẫu nhiên `k` điểm làm tâm cụm ban đầu bằng `rng = np.random.default_rng(seed)` (`rng.choice(len(X), size=k, replace=False)`).
- Lặp tối đa `max_iters`:
  1. Tính khoảng cách Euclidean từ mỗi điểm tới `k` tâm cụm và gán `labels`.
  2. Cập nhật mỗi tâm cụm bằng trung bình các điểm thuộc cụm đó (nếu cụm rỗng thì giữ nguyên tâm cũ).
  3. Dừng sớm nếu tâm cụm không thay đổi (`np.allclose`).
- **Trả về:** `(centroids, labels)` với `centroids` shape `(k, D)` và `labels` mảng 1D số nguyên shape `(N,)`.""",
            "starter_code": """import numpy as np

def kmeans(X: np.ndarray, k: int, max_iters: int = 100, seed: int = 42):
    X = np.asarray(X, dtype=np.float64)
    rng = np.random.default_rng(seed)
    # Viết thuật toán K-Means ở đây
    pass
""",
            "solution_code": """import numpy as np

def kmeans(X: np.ndarray, k: int, max_iters: int = 100, seed: int = 42):
    X = np.asarray(X, dtype=np.float64)
    rng = np.random.default_rng(seed)
    init_idx = rng.choice(len(X), size=k, replace=False)
    centroids = X[init_idx].copy()
    labels = np.zeros(len(X), dtype=int)

    for _ in range(max_iters):
        dists = np.linalg.norm(X[:, None, :] - centroids[None, :, :], axis=2)
        labels = np.argmin(dists, axis=1)
        new_centroids = centroids.copy()
        for j in range(k):
            pts = X[labels == j]
            if len(pts) > 0:
                new_centroids[j] = pts.mean(axis=0)
        if np.allclose(centroids, new_centroids):
            centroids = new_centroids
            break
        centroids = new_centroids
    return centroids, labels
""",
            "hints": [
                "Dùng broadcasting `X[:, None, :] - centroids[None, :, :]` để tính ma trận khoảng cách `(N, k)` không cần vòng lặp.",
                "`np.argmin(dists, axis=1)` trả về chỉ số cụm gần nhất cho mỗi điểm.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm tra shape đầu ra trên tập mall_customers",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "df = load_dataset('mall_customers'); X = df[['annual_income_k','spending_score']].values; c, l = kmeans(X, k=5); assert c.shape == (5, 2) and l.shape == (len(X),); assert len(np.unique(l)) == 5",
                },
                {
                    "name": "Phân tách chính xác 3 cụm tổng hợp tách biệt",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "rng = np.random.default_rng(0); X = np.vstack([rng.normal([0,0], 0.3, (20,2)), rng.normal([8,0], 0.3, (20,2)), rng.normal([0,8], 0.3, (20,2))]); c, l = kmeans(X, 3, seed=1); assert len(np.unique(l[:20])) == 1 and len(np.unique(l[20:40])) == 1 and len(np.unique(l[40:])) == 1",
                },
                {
                    "name": "Kiểm tra bất biến kết quả với seed cố định",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "X = np.array([[0.,0.],[0.,1.],[10.,10.],[10.,11.]]); c1, l1 = kmeans(X, 2, seed=42); c2, l2 = kmeans(X, 2, seed=42); assert np.allclose(c1, c2) and np.array_equal(l1, l2)",
                },
            ],
        },
        # 8. PCA from scratch
        {
            "slug": "pca-from-scratch",
            "title": "Giảm chiều dữ liệu PCA (Principal Component Analysis)",
            "difficulty": "intermediate",
            "category": "Giảm chiều",
            "skill_domain": "unsupervised_ml",
            "course_slug": "unsupervised-learning-discovery",
            "lesson_slug": "pca-eigen-decomposition",
            "dataset_slug": None,
            "prerequisites": ["linear_algebra"],
            "xp_reward": 85,
            "order_index": 8,
            "description_md": """Cài đặt thuật toán **PCA** bằng NumPy (không sử dụng `sklearn.decomposition.PCA`).

### Yêu cầu
Viết hàm `pca_transform(X, n_components)`:
1. Đưa dữ liệu về tâm $0$: $X_c = X - \\bar{X}$.
2. Tính ma trận hiệp phương sai hoặc dùng SVD (`np.linalg.svd` hoặc `np.linalg.eigh`).
3. Chiếu $X_c$ lên `n_components` thành phần chính có phương sai lớn nhất.
4. **Trả về** `(X_projected, explained_variance_ratio)`:
   - `X_projected`: mảng shape `(N, n_components)`
   - `explained_variance_ratio`: mảng 1D shape `(n_components,)` chứa tỷ lệ phương sai giải thích giảm dần (tổng $\\le 1.0$).""",
            "starter_code": """import numpy as np

def pca_transform(X: np.ndarray, n_components: int):
    X = np.asarray(X, dtype=np.float64)
    # Viết thuật toán PCA ở đây
    pass
""",
            "solution_code": """import numpy as np

def pca_transform(X: np.ndarray, n_components: int):
    X = np.asarray(X, dtype=np.float64)
    X_centered = X - np.mean(X, axis=0, keepdims=True)
    cov = np.cov(X_centered, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    idx = np.argsort(eigvals)[::-1]
    eigvals = np.maximum(eigvals[idx], 0.0)
    eigvecs = eigvecs[:, idx]
    total_var = np.sum(eigvals)
    ratio = eigvals[:n_components] / total_var if total_var > 0 else np.zeros(n_components)
    components = eigvecs[:, :n_components]
    X_projected = X_centered @ components
    return X_projected, ratio
""",
            "hints": [
                "Dùng `np.linalg.eigh(cov)` vì ma trận hiệp phương sai đối xứng, sau đó sắp xếp giảm dần theo `np.argsort(eigvals)[::-1]`.",
                "Tỷ lệ phương sai là `eigvals[:n_components] / np.sum(eigvals)`.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm tra shape đầu ra và thứ tự tỷ lệ phương sai",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "rng = np.random.default_rng(42); X = rng.normal(size=(60, 5)); Z, r = pca_transform(X, 2); assert Z.shape == (60, 2) and r.shape == (2,); assert r[0] >= r[1] and r.sum() <= 1.0 + 1e-6",
                },
                {
                    "name": "Bảo toàn >95% phương sai trên dữ liệu có tương quan tuyến tính mạnh",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "t = np.linspace(0, 10, 50); X = np.column_stack([t, 2*t + 1, -t + 3]); Z, r = pca_transform(X, 1); assert r[0] > 0.99",
                },
                {
                    "name": "Kiểm tra tính trực giao của các thành phần chính sau chiếu",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "rng = np.random.default_rng(9); X = rng.normal(size=(100, 4)); Z, r = pca_transform(X, 4); cov_z = np.cov(Z, rowvar=False); off_diag = cov_z - np.diag(np.diag(cov_z)); assert np.allclose(off_diag, 0, atol=1e-7) and np.isclose(r.sum(), 1.0)",
                },
            ],
        },
        # 9. ReLU & Cross-Entropy
        {
            "slug": "relu-and-cross-entropy",
            "title": "ReLU Forward/Backward & Cross-Entropy Đa lớp",
            "difficulty": "intermediate",
            "category": "Deep Learning",
            "skill_domain": "deep_learning",
            "course_slug": "neural-networks-and-transformers",
            "lesson_slug": "activation-relu-and-backprop",
            "dataset_slug": None,
            "prerequisites": ["linear_algebra", "optimization"],
            "xp_reward": 90,
            "order_index": 9,
            "description_md": """Xây dựng các khối tính toán cốt lõi của mạng Nơ-ron sâu: lan truyền thẳng/ngược cho **ReLU** và hàm mất mát **Categorical Cross-Entropy**.

### Yêu cầu
1. `relu_forward(x)`: trả về $\\max(0, x)$.
2. `relu_backward(dout, x)`: nhận gradient từ tầng sau `dout` và đầu vào gốc `x`, trả về `dx = dout * (x > 0)`.
3. `cross_entropy_loss(logits, y_true)`:
   - `logits`: ma trận `(N, K)` chưa qua Softmax.
   - `y_true`: mảng chỉ số lớp nguyên `(N,)` với giá trị trong `0..K-1`.
   - Áp dụng Softmax ổn định số học rồi tính mất mát trung bình $-\\frac{1}{N} \\sum_{i=1}^N \\log(p_{i, y_i} + 10^{-15})$.""",
            "starter_code": """import numpy as np

def relu_forward(x: np.ndarray) -> np.ndarray:
    pass

def relu_backward(dout: np.ndarray, x: np.ndarray) -> np.ndarray:
    pass

def cross_entropy_loss(logits: np.ndarray, y_true: np.ndarray) -> float:
    pass
""",
            "solution_code": """import numpy as np

def relu_forward(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    return np.maximum(0.0, x)

def relu_backward(dout: np.ndarray, x: np.ndarray) -> np.ndarray:
    dout = np.asarray(dout, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    return dout * (x > 0)

def cross_entropy_loss(logits: np.ndarray, y_true: np.ndarray) -> float:
    logits = np.asarray(logits, dtype=np.float64)
    y_true = np.asarray(y_true, dtype=int)
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp_l = np.exp(shifted)
    probs = exp_l / np.sum(exp_l, axis=1, keepdims=True)
    n = logits.shape[0]
    correct_probs = probs[np.arange(n), y_true]
    return float(-np.mean(np.log(correct_probs + 1e-15)))
""",
            "hints": [
                "Dùng `np.maximum(0.0, x)` cho `relu_forward`.",
                "Dùng fancy indexing `probs[np.arange(n), y_true]` để lấy xác suất của đúng nhãn thực tế.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm thử ReLU forward & backward",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "x = np.array([[-1.0, 2.0], [0.0, 3.0]]); assert np.allclose(relu_forward(x), [[0.0, 2.0], [0.0, 3.0]]); dout = np.ones_like(x); assert np.allclose(relu_backward(dout, x), [[0.0, 1.0], [0.0, 1.0]])",
                },
                {
                    "name": "Kiểm thử Categorical Cross-Entropy",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "logits = np.array([[2.0, 0.0, 0.0], [0.0, 2.0, 0.0]]); y = np.array([0, 1]); loss = cross_entropy_loss(logits, y); expected = -np.log(np.exp(2)/(np.exp(2)+2)); assert np.isclose(loss, expected, atol=1e-5)",
                },
                {
                    "name": "Ổn định số với logits lớn",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "logits = np.array([[1000.0, 0.0], [0.0, 1000.0]]); loss = cross_entropy_loss(logits, np.array([0, 1])); assert np.isfinite(loss) and loss < 1e-6",
                },
            ],
        },
        # 10. Scaled Dot-Product Attention
        {
            "slug": "scaled-dot-product-attention",
            "title": "Scaled Dot-Product Attention (Kiến trúc Transformer)",
            "difficulty": "advanced",
            "category": "Transformer & LLM",
            "skill_domain": "deep_learning",
            "course_slug": "neural-networks-and-transformers",
            "lesson_slug": "scaled-dot-product-attention",
            "dataset_slug": None,
            "prerequisites": ["linear_algebra", "deep_learning"],
            "xp_reward": 120,
            "order_index": 10,
            "description_md": """Cài đặt cơ chế **Scaled Dot-Product Attention** trong bài báo *Attention Is All You Need* bằng NumPy.

### Công thức
$$\\text{Attention}(Q, K, V) = \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}} + \\text{mask}\\right) V$$

### Yêu cầu
Viết hàm `scaled_dot_product_attention(Q, K, V, mask=None)`:
- `Q`: `(T_q, d_k)` hoặc `(B, T_q, d_k)`
- `K`: `(T_k, d_k)` hoặc `(B, T_k, d_k)`
- `V`: `(T_k, d_v)` hoặc `(B, T_k, d_v)`
- `mask`: tùy chọn (`None` hoặc mảng cộng trực tiếp vào attention scores trước Softmax, với vị trí bị che có giá trị âm rất lớn như `-1e9`).
- **Trả về:** `(output, attention_weights)` trong đó `attention_weights` có tổng theo chiều cuối `axis=-1` bằng `1.0`.""",
            "starter_code": """import numpy as np

def scaled_dot_product_attention(Q: np.ndarray, K: np.ndarray, V: np.ndarray, mask=None):
    Q = np.asarray(Q, dtype=np.float64)
    K = np.asarray(K, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    # Viết cài đặt Scaled Dot-Product Attention ở đây
    pass
""",
            "solution_code": """import numpy as np

def scaled_dot_product_attention(Q: np.ndarray, K: np.ndarray, V: np.ndarray, mask=None):
    Q = np.asarray(Q, dtype=np.float64)
    K = np.asarray(K, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    d_k = Q.shape[-1]
    scores = np.matmul(Q, np.swapaxes(K, -1, -2)) / np.sqrt(d_k)
    if mask is not None:
        scores = scores + mask
    scores_shifted = scores - np.max(scores, axis=-1, keepdims=True)
    exp_s = np.exp(scores_shifted)
    attn_weights = exp_s / np.sum(exp_s, axis=-1, keepdims=True)
    output = np.matmul(attn_weights, V)
    return output, attn_weights
""",
            "hints": [
                "Dùng `np.swapaxes(K, -1, -2)` và `np.matmul(...)` để hỗ trợ cả đầu vào 2D `(T, d_k)` lẫn 3D `(B, T, d_k)`.",
                "Đừng quên chia cho `np.sqrt(Q.shape[-1])` trước khi cộng `mask` và tính Softmax ổn định số.",
            ],
            "test_cases": [
                {
                    "name": "Kiểm tra shape 2D và tổng trọng số attention = 1",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "Q = np.eye(3, 4); K = np.eye(3, 4); V = np.arange(12.0).reshape(3, 4); out, w = scaled_dot_product_attention(Q, K, V); assert out.shape == (3, 4) and w.shape == (3, 3); assert np.allclose(w.sum(axis=-1), 1.0); assert np.all(np.diag(w) > w[0, 1])",
                },
                {
                    "name": "Kiểm thử Causal Mask che token tương lai",
                    "is_hidden": False,
                    "weight": 35,
                    "code": "T = 4; rng = np.random.default_rng(1); Q = rng.normal(size=(T, 8)); K = rng.normal(size=(T, 8)); V = rng.normal(size=(T, 6)); mask = np.triu(np.ones((T, T)), k=1) * (-1e9); out, w = scaled_dot_product_attention(Q, K, V, mask=mask); upper = w[np.triu_indices(T, k=1)]; assert np.allclose(upper, 0.0, atol=1e-7)",
                },
                {
                    "name": "Kiểm thử tensor Batch 3D (B, T, d)",
                    "is_hidden": True,
                    "weight": 30,
                    "code": "rng = np.random.default_rng(5); Q = rng.normal(size=(2, 5, 16)); K = rng.normal(size=(2, 5, 16)); V = rng.normal(size=(2, 5, 12)); out, w = scaled_dot_product_attention(Q, K, V); assert out.shape == (2, 5, 12) and w.shape == (2, 5, 5); assert np.allclose(w.sum(axis=-1), 1.0)",
                },
            ],
        },
    ] + EXTRA_TENSORTONIC_PROBLEMS

    problem_objs: dict[str, Problem] = {}
    for p_data in problems_data:
        prob = db.query(Problem).filter(Problem.slug == p_data["slug"]).first()
        if not prob:
            prob = Problem(
                slug=p_data["slug"],
                title=p_data["title"],
                difficulty=p_data["difficulty"],
                category=p_data["category"],
                skill_domain=p_data["skill_domain"],
                course_id=course_objs[p_data["course_slug"]].id if p_data.get("course_slug") else None,
                lesson_id=lesson_objs[p_data["lesson_slug"]].id if p_data.get("lesson_slug") else None,
                dataset_id=dataset_map[p_data["dataset_slug"]].id if p_data.get("dataset_slug") else None,
                prerequisites_json=json.dumps(p_data["prerequisites"]),
                description_md=p_data["description_md"],
                starter_code=p_data["starter_code"],
                solution_code=p_data["solution_code"],
                hints_json=json.dumps(p_data["hints"], ensure_ascii=False),
                test_cases_json=json.dumps(p_data["test_cases"], ensure_ascii=False),
                xp_reward=p_data["xp_reward"],
                order_index=p_data["order_index"],
            )
            db.add(prob)
            db.commit()
            db.refresh(prob)
        problem_objs[prob.slug] = prob

    # ---------------- SEED REALISTIC STUDENT PROGRESS ----------------
    for c_slug in ["math-and-optimization-ml", "supervised-ml-and-evaluation"]:
        c_obj = course_objs.get(c_slug)
        if c_obj:
            exists_enr = (
                db.query(CourseEnrollment)
                .filter(CourseEnrollment.user_id == student.id, CourseEnrollment.course_id == c_obj.id)
                .first()
            )
            if not exists_enr:
                db.add(CourseEnrollment(user_id=student.id, course_id=c_obj.id))
    db.commit()

    if db.query(Submission).filter(Submission.user_id == student.id).count() > 0:
        return

    for les_slug in [
        "vector-matrix-broadcasting",
        "softmax-and-numerical-stability",
        "gradient-descent-intuition",
        "linear-regression-normal-equation",
    ]:
        db.add(LessonProgress(user_id=student.id, lesson_id=lesson_objs[les_slug].id, completed=True))

    # 3 passed submissions + 1 failed submission for realistic radar & recommendations
    for slug in ["softmax-from-scratch", "gradient-descent-1d", "knn-iris-classifier"]:
        p = problem_objs[slug]
        tcs = json.loads(p.test_cases_json)
        db.add(
            Submission(
                user_id=student.id,
                problem_id=p.id,
                code=p.solution_code,
                status="passed",
                score=100.0,
                passed_tests=len(tcs),
                total_tests=len(tcs),
                runtime_ms=185,
                stdout="Hoàn thành tất cả kiểm thử.",
                stderr="",
                test_results_json=json.dumps(
                    [{"name": t["name"], "passed": True, "is_hidden": t["is_hidden"], "weight": t["weight"], "message": "Vượt qua kiểm thử."} for t in tcs],
                    ensure_ascii=False,
                ),
                metrics_json="{}",
                plots_json="[]",
            )
        )

    # 1 partial/failed submission on logistic-regression-scratch
    p_fail = problem_objs["logistic-regression-scratch"]
    tcs_fail = json.loads(p_fail.test_cases_json)
    db.add(
        Submission(
            user_id=student.id,
            problem_id=p_fail.id,
            code=p_fail.starter_code,
            status="failed",
            score=40.0,
            passed_tests=2,
            total_tests=len(tcs_fail),
            runtime_ms=140,
            stdout="",
            stderr="",
            test_results_json=json.dumps(
                [
                    {"name": tcs_fail[0]["name"], "passed": True, "is_hidden": False, "weight": 20, "message": "Vượt qua kiểm thử."},
                    {"name": tcs_fail[1]["name"], "passed": True, "is_hidden": False, "weight": 20, "message": "Vượt qua kiểm thử."},
                    {"name": tcs_fail[2]["name"], "passed": False, "is_hidden": False, "weight": 30, "message": "Hàm train_logistic_regression chưa cập nhật trọng số."},
                    {"name": tcs_fail[3]["name"], "passed": False, "is_hidden": True, "weight": 30, "message": "Không vượt qua test ẩn."},
                ],
                ensure_ascii=False,
            ),
            metrics_json="{}",
            plots_json="[]",
        )
    )

    # 1 completed quiz on course 1
    q1 = quiz_objs["math-and-optimization-ml"]
    db.add(
        QuizAttempt(
            user_id=student.id,
            quiz_id=q1.id,
            answers_json=json.dumps([1, 2, 1]),
            score=100.0,
            correct_count=3,
            total_count=3,
        )
    )
    db.commit()
