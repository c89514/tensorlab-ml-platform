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
            "title": "Nền tảng Toán học & Tối ưu hóa cho Học máy",
            "description": "Xây dựng trực giác vững chắc về đại số tuyến tính, hàm Softmax ổn định số, đạo hàm riêng và thuật toán Gradient Descent bằng NumPy từ con số 0.",
            "level": "beginner",
            "category": "Toán & Tối ưu",
            "skill_domain": "linear_algebra",
            "thumbnail_color": "from-cyan-500 to-blue-600",
            "estimated_hours": 5,
            "order_index": 1,
            "lessons": [
                {
                    "slug": "vector-matrix-broadcasting",
                    "title": "Vector, Ma trận & Broadcasting trong NumPy",
                    "duration_minutes": 20,
                    "order_index": 1,
                    "skill_domain": "linear_algebra",
                    "content_md": """### 1. Tại sao Học máy cần Vector hóa?
Trong các mô hình học máy hiện đại, dữ liệu đầu vào thường được biểu diễn dưới dạng ma trận $X \\in \\mathbb{R}^{N \\times D}$, với $N$ là số mẫu và $D$ là số chiều đặc trưng. Thay vì dùng vòng lặp `for` chậm chạp trong Python, phép nhân ma trận và cơ chế **Broadcasting** giúp tính toán song song trên bộ nhớ liên tục.

### 2. Tích vô hướng & Phép chiếu tuyến tính
Với vector trọng số $w \\in \\mathbb{R}^D$ và bias $b \\in \\mathbb{R}$, dự đoán tuyến tính cho toàn bộ tập dữ liệu là:
$$\\hat{y} = Xw + b$$

### 3. Chuẩn vector & Khoảng cách
- **Chuẩn $L_2$ (Euclidean)**: $\\|x\\|_2 = \\sqrt{\\sum_{i=1}^D x_i^2}$
- **Khoảng cách Euclidean giữa hai mẫu**: $d(u, v) = \\|u - v\\|_2$

> **Mẹo thực chiến:** Luôn kiểm tra thuộc tính `.shape` và sử dụng `keepdims=True` khi thực hiện phép giảm chiều (`np.sum`, `np.max`, `np.mean`) để broadcasting không bị lệch trục.""",
                    "code_example": """import numpy as np

X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
# Chuẩn hóa Z-score theo từng cột (axis=0)
mean = np.mean(X, axis=0, keepdims=True)
std = np.std(X, axis=0, keepdims=True)
X_norm = (X - mean) / std
print("Shape:", X_norm.shape)
print(np.round(X_norm, 3))""",
                },
                {
                    "slug": "softmax-and-numerical-stability",
                    "title": "Hàm Softmax & Ổn định Số học (Numerical Stability)",
                    "duration_minutes": 25,
                    "order_index": 2,
                    "skill_domain": "linear_algebra",
                    "content_md": """### 1. Định nghĩa Softmax
Hàm Softmax biến đổi vector logits $z = (z_1, \\dots, z_K)$ thành phân phối xác suất:
$$\\text{softmax}(z_i) = \\frac{e^{z_i}}{\\sum_{j=1}^{K} e^{z_j}}$$

### 2. Vấn đề tràn số (Overflow)
Nếu $z_i = 1000$, giá trị $e^{1000}$ vượt quá giới hạn dấu phẩy động 64-bit (`inf`), dẫn đến `inf / inf = NaN`.

### 3. Giải pháp Log-Sum-Exp Trick
Ta trừ đi phần tử lớn nhất $c = \\max_j z_j$ trước khi lấy mũ:
$$\\text{softmax}(z_i) = \\frac{e^{z_i - c}}{\\sum_{j=1}^{K} e^{z_j - c}}$$
Giá trị lớn nhất trong số mũ lúc này là $0$ ($e^0 = 1$), đảm bảo **không bao giờ tràn số** mà kết quả toán học hoàn toàn giữ nguyên!""",
                    "code_example": """import numpy as np

logits = np.array([1000.0, 1001.0, 999.0])
shifted = logits - np.max(logits)
probs = np.exp(shifted) / np.sum(np.exp(shifted))
print("Xác suất:", np.round(probs, 4), "Tổng:", probs.sum())""",
                },
                {
                    "slug": "gradient-descent-intuition",
                    "title": "Đạo hàm & Thuật toán Gradient Descent",
                    "duration_minutes": 25,
                    "order_index": 3,
                    "skill_domain": "optimization",
                    "content_md": """### 1. Mục tiêu tối ưu hóa
Huấn luyện mô hình ML thực chất là tìm tham số $\\theta$ cực tiểu hóa hàm mất mát $\\mathcal{L}(\\theta)$:
$$\\theta^* = \\arg\\min_{\\theta} \\mathcal{L}(\\theta)$$

### 2. Quy tắc cập nhật Gradient Descent
Gradient $\\nabla_{\\theta} \\mathcal{L}(\\theta)$ chỉ hướng tăng nhanh nhất của hàm số. Vì vậy, để đi xuống đáy thung lũng, ta bước ngược hướng gradient với tốc độ học (learning rate) $\\eta > 0$:
$$\\theta_{t+1} = \\theta_t - \\eta \\nabla_{\\theta} \\mathcal{L}(\\theta_t)$$

### 3. Ảnh hưởng của Learning Rate $\\eta$
- $\\eta$ quá nhỏ: Hội tụ rất chậm.
- $\\eta$ quá lớn: Bước nhảy vọt qua điểm cực tiểu, làm loss dao động hoặc phân kỳ.""",
                    "code_example": """import numpy as np

# Cực tiểu hóa f(x) = (x - 3)^2 -> f'(x) = 2(x - 3)
x = -4.0
lr = 0.2
for step in range(10):
    x = x - lr * (2 * (x - 3))
    print(f"Bước {step+1}: x = {x:.4f}, f(x) = {(x-3)**2:.5f}")""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra: Toán học & Tối ưu hóa",
                "skill_domain": "linear_algebra",
                "questions": [
                    {
                        "id": "q1",
                        "question": "Tại sao cần trừ đi max(z) trước khi tính exp(z) trong hàm Softmax?",
                        "options": [
                            "Để tăng tốc độ tính tích phân",
                            "Để tránh hiện tượng tràn số (overflow) gây ra NaN mà vẫn giữ nguyên kết quả xác suất",
                            "Để biến đổi tất cả giá trị đầu ra thành số âm",
                            "Để giảm số chiều của vector logits",
                        ],
                        "correct_index": 1,
                        "explanation": "Vì e^(z - c) / sum(e^(z - c)) = e^z / sum(e^z), trừ max(z) giúp số mũ lớn nhất bằng 0 nên không bao giờ bị tràn số float64.",
                    },
                    {
                        "id": "q2",
                        "question": "Trong công thức Gradient Descent: x_{t+1} = x_t - lr * grad, điều gì xảy ra nếu learning rate (lr) quá lớn?",
                        "options": [
                            "Mô hình luôn hội tụ nhanh hơn về đúng cực tiểu toàn cục",
                            "Gradient tự động bằng 0",
                            "Hàm mất mát có thể dao động mạnh hoặc phân kỳ ra vô cực",
                            "Số chiều của ma trận trọng số bị thay đổi",
                        ],
                        "correct_index": 2,
                        "explanation": "Learning rate quá lớn khiến bước nhảy vượt qua thung lũng cực tiểu sang sườn dốc đối diện với độ cao lớn hơn.",
                    },
                    {
                        "id": "q3",
                        "question": "Cho ma trận X có shape (100, 5) và w có shape (5,). Kết quả X @ w có shape là bao nhiêu?",
                        "options": ["(5, 100)", "(100,)", "(100, 5)", "(5,)"],
                        "correct_index": 1,
                        "explanation": "Phép nhân ma trận (100, 5) với vector (5,) cho ra vector 1D có shape (100,).",
                    },
                ],
            },
        },
        {
            "slug": "supervised-ml-and-evaluation",
            "title": "Học máy Có giám sát & Quy trình Đánh giá Mô hình",
            "description": "Làm chủ Hồi quy Tuyến tính, Hồi quy Logistic, K-Nearest Neighbors và quy trình chuẩn hóa dữ liệu, tránh rò rỉ dữ liệu (Data Leakage) trên các tập dữ liệu thực tế.",
            "level": "intermediate",
            "category": "Học máy Có giám sát",
            "skill_domain": "supervised_ml",
            "thumbnail_color": "from-emerald-500 to-teal-600",
            "estimated_hours": 8,
            "order_index": 2,
            "lessons": [
                {
                    "slug": "linear-regression-normal-equation",
                    "title": "Hồi quy Tuyến tính & Phương trình Chuẩn (Normal Equation)",
                    "duration_minutes": 25,
                    "order_index": 1,
                    "skill_domain": "supervised_ml",
                    "content_md": """### 1. Mô hình Hồi quy Tuyến tính
Cho tập huấn luyện $(X, y)$, ta tìm $w, b$ sao cho hàm sai số bình phương trung bình (MSE) nhỏ nhất:
$$\\text{MSE} = \\frac{1}{N} \\sum_{i=1}^{N} (\\hat{y}_i - y_i)^2$$

### 2. Nghiệm giải tích (Normal Equation)
Khi bổ sung cột $1$ vào $X$ để gộp $b$ vào vector tham số $\\theta = [w; b]$, nghiệm tối ưu đóng có dạng:
$$\\theta^* = (X_b^T X_b)^{-1} X_b^T y$$
Trong thực tế lập trình, nên dùng `np.linalg.pinv` (giả nghịch đảo Moore-Penrose) hoặc `np.linalg.lstsq` để ổn định ngay cả khi các cột bị đa cộng tuyến.

### 3. Hệ số xác định $R^2$
$$R^2 = 1 - \\frac{\\sum (y_i - \\hat{y}_i)^2}{\\sum (y_i - \\bar{y})^2}$$
$R^2$ càng gần $1.0$ chứng tỏ mô hình giải thích tốt phương sai của dữ liệu.""",
                    "code_example": """import numpy as np

df = load_dataset("housing_vn")
print("Số dòng:", len(df), "Các cột:", list(df.columns))
print(df.head(3))""",
                },
                {
                    "slug": "logistic-regression-classification",
                    "title": "Hồi quy Logistic & Hàm mất mát Cross-Entropy",
                    "duration_minutes": 30,
                    "order_index": 2,
                    "skill_domain": "supervised_ml",
                    "content_md": """### 1. Từ hồi quy sang phân loại nhị phân
Hồi quy Logistic ánh xạ tổ hợp tuyến tính $z = Xw + b$ qua hàm Sigmoid để thu được xác suất thuộc lớp $1$:
$$\\sigma(z) = \\frac{1}{1 + e^{-z}} \\in (0, 1)$$

### 2. Binary Cross-Entropy (Log Loss)
$$\\mathcal{L}(w, b) = -\\frac{1}{N} \\sum_{i=1}^N \\left[ y_i \\log(\\hat{p}_i) + (1 - y_i) \\log(1 - \\hat{p}_i) \\right]$$

### 3. Đạo hàm cực đẹp của Logistic Regression
$$\\nabla_w \\mathcal{L} = \\frac{1}{N} X^T (\\hat{p} - y), \\quad \\nabla_b \\mathcal{L} = \\frac{1}{N} \\sum_{i=1}^N (\\hat{p}_i - y_i)$$
*Lưu ý:* Luôn clip $\\hat{p}$ trong $[10^{-15}, 1 - 10^{-15}]$ trước khi tính `np.log`!""",
                    "code_example": """import numpy as np

z = np.linspace(-6, 6, 7)
sig = 1 / (1 + np.exp(-z))
print("Sigmoid:", np.round(sig, 4))""",
                },
                {
                    "slug": "data-pipeline-and-evaluation-metrics",
                    "title": "Xử lý Dữ liệu, Confusion Matrix & F1-Score",
                    "duration_minutes": 25,
                    "order_index": 3,
                    "skill_domain": "evaluation",
                    "content_md": """### 1. Tại sao Accuracy chưa đủ?
Trong bài toán dự báo khách hàng rời bỏ (Churn) hay phát hiện gian lận, dữ liệu thường mất cân bằng lớp. Nếu 95% mẫu thuộc lớp 0, một mô hình đoán bừa toàn số 0 vẫn đạt 95% Accuracy nhưng vô dụng.

### 2. Precision, Recall và F1-Score
- **Precision** $= \\frac{TP}{TP + FP}$ (Trong số dự đoán Dương tính, bao nhiêu % đúng?)
- **Recall** $= \\frac{TP}{TP + FN}$ (Trong số thực tế Dương tính, bắt được bao nhiêu %?)
- **F1-Score** $= 2 \\cdot \\frac{\\text{Precision} \\cdot \\text{Recall}}{\\text{Precision} + \\text{Recall}}$

### 3. Chống Data Leakage
Mọi bước `StandardScaler` hay `OneHotEncoder` phải đặt trong `Pipeline` hoặc chỉ `.fit()` trên **tập train**, tuyệt đối không `.fit()` trên toàn bộ tập dữ liệu trước khi chia `train_test_split`.""",
                    "code_example": """from sklearn.metrics import classification_report
y_true = [1, 0, 1, 1, 0, 0, 1, 0]
y_pred = [1, 0, 0, 1, 0, 1, 1, 0]
print(classification_report(y_true, y_pred, digits=3))""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra: Học máy Có giám sát & Đánh giá",
                "skill_domain": "supervised_ml",
                "questions": [
                    {
                        "id": "q1",
                        "question": "Tại sao cần clip xác suất dự đoán vào [1e-15, 1 - 1e-15] khi tính Binary Cross-Entropy?",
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
                        "id": "q2",
                        "question": "Hành động nào gây ra lỗi rò rỉ dữ liệu (Data Leakage)?",
                        "options": [
                            "Dùng StandardScaler().fit_transform(X) trên toàn bộ dữ liệu trước khi gọi train_test_split",
                            "Đặt StandardScaler bên trong sklearn.pipeline.Pipeline",
                            "Dùng random_state cố định khi chia tập train/test",
                            "Tính F1-score trên tập test độc lập",
                        ],
                        "correct_index": 0,
                        "explanation": "Chuẩn hóa trên toàn bộ tập dữ liệu làm mean và std của tập test bị rò rỉ vào quá trình huấn luyện.",
                    },
                    {
                        "id": "q3",
                        "question": "Khi dữ liệu mất cân bằng lớp nghiêm trọng, chỉ số nào phản ánh tốt hơn Accuracy?",
                        "options": ["Mean Squared Error", "F1-Score (hoặc Precision/Recall)", "R-squared", "Số lượng epoch"],
                        "correct_index": 1,
                        "explanation": "F1-Score cân bằng giữa Precision và Recall trên lớp thiểu số quan tâm.",
                    },
                ],
            },
        },
        {
            "slug": "unsupervised-learning-discovery",
            "title": "Học không giám sát & Khai phá Dữ liệu",
            "description": "Tìm hiểu cách tự động phân khúc dữ liệu không nhãn với thuật toán K-Means và giảm chiều dữ liệu bảo toàn phương sai bằng PCA (Principal Component Analysis).",
            "level": "intermediate",
            "category": "Học không giám sát",
            "skill_domain": "unsupervised_ml",
            "thumbnail_color": "from-violet-500 to-purple-600",
            "estimated_hours": 5,
            "order_index": 3,
            "lessons": [
                {
                    "slug": "kmeans-clustering-intuition",
                    "title": "Thuật toán Phân cụm K-Means từ đầu",
                    "duration_minutes": 25,
                    "order_index": 1,
                    "skill_domain": "unsupervised_ml",
                    "content_md": """### 1. Ý tưởng K-Means
K-Means chia $N$ điểm dữ liệu vào $K$ cụm sao cho tổng bình phương khoảng cách từ các điểm tới tâm cụm (inertia / WCSS) nhỏ nhất:
$$J = \\sum_{k=1}^{K} \\sum_{x_i \\in C_k} \\|x_i - \\mu_k\\|_2^2$$

### 2. Hai bước lặp (Expectation - Maximization)
1. **Gán cụm (Assignment):** Mỗi điểm chọn tâm cụm $\\mu_k$ gần nhất theo khoảng cách Euclidean.
2. **Cập nhật tâm (Update):** Tâm cụm mới là trung bình cộng các điểm thuộc cụm đó: $\\mu_k = \\frac{1}{|C_k|}\\sum_{x_i \\in C_k} x_i$.
Lặp lại cho đến khi tâm cụm hội tụ hoặc đạt `max_iters`.""",
                    "code_example": """import numpy as np
df = load_dataset("mall_customers")
print("Kích thước dữ liệu khách hàng:", df.shape)
print(df.describe().round(2))""",
                },
                {
                    "slug": "pca-eigen-decomposition",
                    "title": "Giảm chiều dữ liệu với PCA & Ma trận Hiệp phương sai",
                    "duration_minutes": 30,
                    "order_index": 2,
                    "skill_domain": "unsupervised_ml",
                    "content_md": """### 1. Mục tiêu của PCA
PCA tìm các trục trực giao mới (Principal Components) sao cho hình chiếu dữ liệu lên các trục này giữ lại được nhiều **phương sai** nhất.

### 2. Các bước thực hiện PCA chuẩn
1. **Chuẩn hóa tâm (Centering):** $X_c = X - \\bar{X}$.
2. **Tính ma trận hiệp phương sai:** $\\Sigma = \\frac{1}{N-1} X_c^T X_c$.
3. **Phân rã trị riêng hoặc SVD:** Tìm trị riêng $\\lambda_i$ và vector riêng $v_i$, sắp xếp giảm dần theo $\\lambda_i$.
4. **Chiếu dữ liệu:** Chọn $k$ vector riêng đầu tiên $W_k \\in \\mathbb{R}^{D \\times k}$, ta có $Z = X_c W_k$.
Tỷ lệ phương sai giải thích của thành phần thứ $i$ là $\\frac{\\lambda_i}{\\sum_j \\lambda_j}$.""",
                    "code_example": """import numpy as np
X = np.random.default_rng(0).normal(size=(50, 4))
Xc = X - X.mean(axis=0)
cov = np.cov(Xc, rowvar=False)
eigvals, eigvecs = np.linalg.eigh(cov)
print("Trị riêng tăng dần:", np.round(eigvals, 3))""",
                },
                {
                    "slug": "evaluating-unsupervised-models",
                    "title": "Chọn số cụm K tối ưu & Trực quan hóa Phân khúc",
                    "duration_minutes": 20,
                    "order_index": 3,
                    "skill_domain": "unsupervised_ml",
                    "content_md": """### 1. Phương pháp Khuỷu tay (Elbow Method)
Chạy K-Means với $K = 1, 2, \\dots, 10$ và vẽ đồ thị Inertia. Điểm gãy ("khuỷu tay") là nơi tốc độ giảm inertia chậm lại rõ rệt.

### 2. Hệ số Silhouette
Đo mức độ gắn kết trong cụm so với cụm lân cận gần nhất, nằm trong $[-1, 1]$ (càng gần $1$ phân cụm càng tách bạch).""",
                    "code_example": """print("Dùng Playground để vẽ biểu đồ phân cụm K-Means trên mall_customers!")""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra: Học không giám sát",
                "skill_domain": "unsupervised_ml",
                "questions": [
                    {
                        "id": "q1",
                        "question": "Trước khi tính ma trận hiệp phương sai trong PCA, bước bắt buộc đầu tiên là gì?",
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
                        "id": "q2",
                        "question": "Trong K-Means, bước cập nhật tâm cụm thực hiện phép tính gì?",
                        "options": [
                            "Tìm trung vị của tất cả điểm trên toàn tập dữ liệu",
                            "Tính trung bình cộng (mean) tọa độ các điểm đang được gán vào cụm đó",
                            "Chọn điểm xa nhất làm tâm mới",
                            "Tính tích có hướng các vector",
                        ],
                        "correct_index": 1,
                        "explanation": "Trung bình cộng là điểm cực tiểu hóa tổng bình phương khoảng cách Euclidean trong cụm.",
                    },
                ],
            },
        },
        {
            "slug": "neural-networks-and-transformers",
            "title": "Mạng Nơ-ron & Kiến trúc Transformer từ đầu",
            "description": "Hiểu sâu bản chất lan truyền thẳng, lan truyền ngược (Backpropagation) qua ReLU/Cross-Entropy và tự tay lập trình cơ chế Scaled Dot-Product Attention — trái tim của LLM.",
            "level": "advanced",
            "category": "Deep Learning",
            "skill_domain": "deep_learning",
            "thumbnail_color": "from-amber-500 to-rose-600",
            "estimated_hours": 10,
            "order_index": 4,
            "lessons": [
                {
                    "slug": "activation-relu-and-backprop",
                    "title": "Hàm kích hoạt ReLU & Lan truyền ngược (Backpropagation)",
                    "duration_minutes": 25,
                    "order_index": 1,
                    "skill_domain": "deep_learning",
                    "content_md": """### 1. ReLU Forward & Backward
Hàm kích hoạt phổ biến nhất trong mạng sâu là ReLU:
$$\\text{ReLU}(x) = \\max(0, x)$$
Trong lan truyền ngược, theo quy tắc dây chuyền (Chain Rule), gradient đi qua ReLU chỉ giữ nguyên tại các vị trí $x > 0$ và bằng $0$ tại $x \\le 0$:
$$\\frac{\\partial \\mathcal{L}}{\\partial x} = \\frac{\\partial \\mathcal{L}}{\\partial y} \\odot \\mathbb{I}(x > 0)$$

### 2. Cross-Entropy cho phân loại đa lớp
Với nhãn đúng $y_i \\in \\{0, \\dots, K-1\\}$ và xác suất $P_{i, c}$:
$$\\mathcal{L} = -\\frac{1}{N} \\sum_{i=1}^{N} \\log(P_{i, y_i} + \\epsilon)$$""",
                    "code_example": """import numpy as np
x = np.array([-2.0, 0.0, 3.5])
dy = np.array([1.0, 1.0, 2.0])
dx = dy * (x > 0)
print("dx:", dx)""",
                },
                {
                    "slug": "scaled-dot-product-attention",
                    "title": "Cơ chế Scaled Dot-Product Attention (Attention Is All You Need)",
                    "duration_minutes": 35,
                    "order_index": 2,
                    "skill_domain": "deep_learning",
                    "content_md": """### 1. Công thức Attention kinh điển
Với ma trận Query $Q \\in \\mathbb{R}^{T_q \\times d_k}$, Key $K \\in \\mathbb{R}^{T_k \\times d_k}$ và Value $V \\in \\mathbb{R}^{T_k \\times d_v}$:
$$\\text{Attention}(Q, K, V) = \\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}} + M\\right) V$$

### 2. Tại sao phải chia cho $\\sqrt{d_k}$?
Khi $d_k$ lớn, tích vô hướng $QK^T$ có phương sai tỷ lệ thuận với $d_k$. Nếu không chia cho $\\sqrt{d_k}$, giá trị rơi vào vùng bão hòa của Softmax khiến gradient gần như bằng $0$.

### 3. Causal Masking cho mô hình sinh ngôn ngữ (GPT)
Để token tại vị trí $t$ không "nhìn trộm" token tương lai $t+1$, ta cộng ma trận mask $M$ với giá trị $-\\infty$ (hoặc $-10^9$) tại tam giác trên trước khi qua Softmax.""",
                    "code_example": """import numpy as np
T = 4
causal_mask = np.triu(np.ones((T, T)), k=1) * (-1e9)
print("Causal Mask:\\n", causal_mask)""",
                },
                {
                    "slug": "transformer-architecture-overview",
                    "title": "Tổng quan Multi-Head Attention & Residual Connection",
                    "duration_minutes": 25,
                    "order_index": 3,
                    "skill_domain": "deep_learning",
                    "content_md": """### 1. Multi-Head Attention
Thay vì chỉ tính một phép Attention duy nhất, Transformer chiếu $Q, K, V$ sang $h$ không gian con khác nhau để mỗi "head" học một loại quan hệ ngữ cảnh riêng (cú pháp, ngữ nghĩa, tham chiếu).

### 2. Residual Connection & LayerNorm
Mỗi khối Encoder/Decoder đều bọc bởi $\\text{LayerNorm}(x + \\text{Sublayer}(x))$ giúp dòng gradient truyền thông suốt qua hàng chục tầng mạng.""",
                    "code_example": """print("Hoàn thành bài tập Scaled Dot-Product Attention để kiểm chứng trực tiếp bằng code!")""",
                },
            ],
            "quiz": {
                "title": "Kiểm tra: Deep Learning & Transformer",
                "skill_domain": "deep_learning",
                "questions": [
                    {
                        "id": "q1",
                        "question": "Trong công thức Scaled Dot-Product Attention, việc chia QK^T cho sqrt(d_k) nhằm mục đích gì?",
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
                        "id": "q2",
                        "question": "Khi dùng Causal Mask trong Transformer decoder, các phần tử bị che (masked) cần đặt giá trị bao nhiêu trước Softmax?",
                        "options": ["0", "1", "-1e9 (hoặc -inf)", "+1e9"],
                        "correct_index": 2,
                        "explanation": "Sau khi đi qua exp(-inf), trọng số attention tại vị trí bị che trở về 0.",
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
                    duration_minutes=l_data["duration_minutes"],
                    order_index=l_data["order_index"],
                    skill_domain=l_data["skill_domain"],
                )
                db.add(lesson)
                db.commit()
                db.refresh(lesson)
            lesson_objs[lesson.slug] = lesson

        q_data = c_data["quiz"]
        quiz = db.query(Quiz).filter(Quiz.course_id == course.id, Quiz.title == q_data["title"]).first()
        if not quiz:
            quiz = Quiz(
                course_id=course.id,
                title=q_data["title"],
                skill_domain=q_data["skill_domain"],
                questions_json=json.dumps(q_data["questions"], ensure_ascii=False),
            )
            db.add(quiz)
            db.commit()
            db.refresh(quiz)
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
