"""Extra TensorTonic-inspired courses, lessons, quizzes, and 16 coding problems."""

EXTRA_COURSES_DATA = [
    {
        "slug": "nlp-cv-recsys-from-scratch",
        "title": "Khóa 5: Thị giác Máy tính, NLP & Hệ Gợi ý Thực chiến",
        "description": "Đi từ các kiến trúc CNN kinh điển (LeNet-5, ResNet, Faster R-CNN / IoU) đến biểu diễn văn bản TF-IDF, BLEU Score và Hệ gợi ý tìm kiếm vector tương đồng.",
        "level": "intermediate",
        "category": "NLP, CV & RecSys",
        "skill_domain": "nlp_cv",
        "thumbnail_color": "from-pink-500 to-rose-600",
        "estimated_hours": 3,
        "order_index": 5,
        "lessons": [
            {
                "slug": "cnn-lenet-to-resnet-vision",
                "title": "Bài 5.1: Từ LeNet-5, AlexNet đến Mạng Tích chập CNN",
                "duration_minutes": 25,
                "order_index": 1,
                "skill_domain": "nlp_cv",
                "video_url": "https://www.youtube.com/watch?v=E7IVOTTPyvc",
                "video_title": "[CV] Bài 1: LeNet-5 & Mạng Tích Chập CNN (Paper → Code) — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Tại sao ảnh cần CNN thay vì MLP?)
Một bức ảnh màu kích thước nhỏ $224 \\times 224 \\times 3$ đã có tới **150,528** pixel. Nếu nối thẳng vào lớp ẩn $1{,}000$ nơ-ron của mạng MLP thông thường, chỉ riêng tầng đầu đã tốn hơn **150 triệu tham số**! Hơn nữa, MLP làm mất cấu trúc không gian (pixel hàng xóm).

**CNN (Convolutional Neural Network)** giải quyết bằng cách dùng các **bộ lọc nhỏ (Kernel $3 \\times 3$)** trượt qua toàn bộ ảnh để phát hiện cạnh, góc, rồi ghép thành hình khối phức tạp.

### 2. Công thức tính kích thước đầu ra của lớp Conv2D
Cho ảnh vuông cạnh $W$, bộ lọc kích thước $K$, lề đệm (Padding) $P$ và bước trượt (Stride) $S$:
$$W_{\\text{out}} = \\left\\lfloor \\frac{W - K + 2P}{S} \\right\\rfloor + 1$$

### 3. Ví dụ tính tay cụ thể
Cho ảnh kích thước $W = 28$, dùng kernel $K = 3$, padding $P = 1$, stride $S = 1$:
$$W_{\\text{out}} = \\left\\lfloor \\frac{28 - 3 + 2(1)}{1} \\right\\rfloor + 1 = 28$$
Với `K=3, P=1, S=1`, kích thước không gian ảnh giữ nguyên như ban đầu (`same padding`)!

### 4. Mẹo nắm vững Paper → Code
Từ LeNet-5 (1998) -> AlexNet (2012, thêm ReLU & Dropout) -> VGG-16 (chồng các bộ lọc $3\\times 3$) -> ResNet (thêm đường tắt $F(x)+x$), tất cả đều mở rộng dựa trên đúng phép tích chập 2D này.""",
                "code_example": """import numpy as np

# Ví dụ phép tích chập 2D cơ bản với kernel phát hiện cạnh dọc
img = np.array([[10, 10, 0, 0], [10, 10, 0, 0], [10, 10, 0, 0], [10, 10, 0, 0]], dtype=float)
kernel = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]], dtype=float)
out = np.zeros((2, 2))
for i in range(2):
    for j in range(2):
        out[i, j] = np.sum(img[i:i+3, j:j+3] * kernel)
print("Feature map phát hiện biên dọc:\\n", out)""",
            },
            {
                "slug": "cv-iou-and-patch-vision",
                "title": "Bài 5.2: Object Detection (Faster R-CNN, IoU) & ViT Patching",
                "duration_minutes": 25,
                "order_index": 2,
                "skill_domain": "nlp_cv",
                "video_url": "https://www.youtube.com/watch?v=0FOOmGjA63M",
                "video_title": "[CV] Bài 7: Faster R-CNN Giải thích Trực quan (Anchor Boxes, IoU/NMS) — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Chấm điểm khung nhận diện vật thể)
Trong bài toán Phát hiện Vật thể (Faster R-CNN, YOLO), mô hình vẽ một hình chữ nhật dự đoán quanh chiếc xe hơi. Làm sao biết khung vẽ đó **chính xác hay bị lệch**? Ta đo phần diện tích trùng khớp giữa khung dự đoán $A$ và khung đáp án thật $B$ thông qua chỉ số **IoU**.

### 2. Công thức Intersection over Union (IoU) & Vision Transformer Patching
- **Chỉ số IoU**:
  $$\\text{IoU}(A, B) = \\frac{\\text{Area}(A \\cap B)}{\\text{Area}(A \\cup B)} \\in [0, 1]$$
  Với $\\text{Area}(A \\cup B) = \\text{Area}(A) + \\text{Area}(B) - \\text{Area}(A \\cap B)$. Thông thường $\\text{IoU} \\ge 0.5$ được tính là phát hiện đúng!
- **Patch Embedding trong ViT**: Chia ảnh $(H, W, C)$ thành các mảnh vuông kích thước $P \\times P$, trải phẳng mỗi mảnh thành vector $P^2 C$ chiều, chiếu sang chiều $D$ và ghép token `[CLS]` ở đầu chuỗi.

### 3. Ví dụ tính tay IoU giữa 2 khung tọa độ `[x1, y1, x2, y2]`
Cho `A = [0, 0, 10, 10]` (diện tích $100$) và `B = [5, 5, 15, 15]` (diện tích $100$):
- Tọa độ vùng giao: `x_left = max(0, 5) = 5`, `y_top = max(0, 5) = 5`, `x_right = min(10, 15) = 10`, `y_bot = min(10, 15) = 10`.
- Diện tích giao $= (10 - 5) \\times (10 - 5) = 25$.
- Diện tích hợp $= 100 + 100 - 25 = 175 \\Rightarrow \\text{IoU} = 25 / 175 \\approx 0.143$.

### 4. Lỗi thường gặp khi code IoU
Nếu hai khung không chạm nhau (`x_right <= x_left` hoặc `y_bot <= y_top`), hiệu tọa độ bị số âm! Luôn kẹp bằng `max(0, x_right - x_left)` trước khi nhân.""",
                "code_example": """import numpy as np
b1 = [0, 0, 10, 10]
b2 = [5, 5, 15, 15]
inter = max(0, min(b1[2], b2[2]) - max(b1[0], b2[0])) * max(0, min(b1[3], b2[3]) - max(b1[1], b2[1]))
area1 = (b1[2] - b1[0]) * (b1[3] - b1[1])
area2 = (b2[2] - b2[0]) * (b2[3] - b2[1])
iou = inter / (area1 + area2 - inter)
print(f"Giao = {inter}, IoU = {iou:.4f}")""",
            },
            {
                "slug": "tfidf-and-bleu-nlp",
                "title": "Bài 5.3: Biểu diễn văn bản TF-IDF & Đánh giá BLEU Score",
                "duration_minutes": 20,
                "order_index": 3,
                "skill_domain": "nlp_cv",
                "video_url": "https://www.youtube.com/watch?v=XEdJwjpkzpU",
                "video_title": "[ML-CB] Chương 4.2 (Code): Cài đặt Mô hình Softmax Regression — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Từ nào thực sự phân biệt văn bản?)
Máy tính không đọc hiểu chữ viết trực tiếp mà phải biến câu thành vector số. Tuy nhiên, nếu chỉ đếm số lần xuất hiện từ, các từ nối như *"là, và, của"* sẽ áp đảo toàn bộ câu. **TF-IDF** giải quyết bằng cách vừa thưởng cho từ xuất hiện nhiều trong bài viết hiện tại (**TF**), vừa phạt nặng những từ quá phổ thông ở bài nào cũng gặp (**IDF**).

### 2. Công thức TF-IDF & BLEU Score
- **TF-IDF**:
  $$\\text{TF}(t, d) = \\frac{\\text{count}(t, d)}{|d|}, \\quad \\text{IDF}(t) = \\ln\\left(\\frac{1 + N}{1 + \\text{df}(t)}\\right) + 1$$
  Sau đó chuẩn hóa $L_2$ từng hàng để so sánh Cosine công bằng không phụ thuộc câu dài hay ngắn.
- **BLEU Score** (Dịch máy): Tính trung bình nhân độ chính xác n-gram có cắt ngưỡng kết hợp hệ số phạt câu quá ngắn (**Brevity Penalty**):
  $$\\text{BLEU} = \\text{BP} \\cdot \\exp\\left(\\frac{1}{N} \\sum_{n=1}^{N} \\ln p_n\\right), \\quad \\text{BP} = \\begin{cases} e^{1 - r/c} & c \\le r \\\\ 1 & c > r \\end{cases}$$

### 3. Mẹo lập trình với Clipped Precision trong BLEU
Nếu câu tham chiếu có 1 từ `"mèo"`, nhưng mô hình lặp `"mèo mèo mèo"`, số lần đếm đúng tối đa bị cắt ngưỡng bằng đúng số lần từ đó xuất hiện trong câu tham chiếu (`min(count_pred, count_ref)`).""",
                "code_example": """import numpy as np
docs = ["hoc may co ban", "hoc sau va nlp", "may tinh va du lieu"]
vocab = sorted(set(w for d in docs for w in d.split()))
print("Từ vựng:", vocab)""",
            },
            {
                "slug": "collaborative-filtering-recsys",
                "title": "Bài 5.4: Lọc cộng tác & Tìm kiếm Vector Tương đồng",
                "duration_minutes": 20,
                "order_index": 4,
                "skill_domain": "nlp_cv",
                "video_url": "https://www.youtube.com/watch?v=NWi_oQ916EM",
                "video_title": "[IR] DINOv2 + FAISS: Tìm kiếm Tương đồng Vector với FastAPI — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Khẩu vị chấm sao của từng người)
Giả sử người dùng An dễ tính (phim nào cũng chấm 4–5 sao), còn Bình khó tính (thích lắm mới cho 3 sao). Nếu tính Cosine trực tiếp trên bảng điểm thô, thuật toán sẽ nhầm tưởng sở thích của An và Bình trái ngược nhau hoàn toàn! **Adjusted Cosine Similarity** khắc phục bằng cách trừ đi điểm trung bình của chính người dùng đó trước khi so sánh.

### 2. Công thức Adjusted Cosine Similarity
Gọi $\\bar{R}_u$ là điểm trung bình của người dùng $u$ trên tất cả sản phẩm họ đã đánh giá ($R_{u, k} > 0$). Độ tương đồng giữa sản phẩm $i$ và $j$ tính trên tập người dùng $U_{ij}$ đã đánh giá **cả hai** sản phẩm:
$$\\text{sim}(i, j) = \\frac{\\sum_{u \\in U_{ij}} (R_{u,i} - \\bar{R}_u)(R_{u,j} - \\bar{R}_u)}{\\sqrt{\\sum_{u \\in U_{ij}} (R_{u,i} - \\bar{R}_u)^2}\\sqrt{\\sum_{u \\in U_{ij}} (R_{u,j} - \\bar{R}_u)^2}}$$

### 3. Mẹo xử lý số 0 (Chưa đánh giá)
- Khi tính $\\bar{R}_u$, **tuyệt đối không** tính gộp các ô bằng `0` (ô chưa đánh giá), mà chỉ lấy trung bình trên các ô khác `0`.
- Nếu mẫu số bằng `0` (không có người dùng chung hoặc phương sai bằng 0), trả về `0.0`.""",
                "code_example": """import numpy as np
R = np.array([[5.0, 3.0, 0.0], [4.0, 0.0, 2.0], [1.0, 2.0, 5.0]])
print("Ma trận đánh giá (0 = chưa đánh giá):\\n", R)
for u in range(len(R)):
    rated = R[u][R[u] > 0]
    print(f"User {u} điểm trung bình: {rated.mean():.2f}")""",
            },
        ],
        "quiz": {
            "title": "Kiểm tra Khóa 5: Thị giác Máy tính, NLP & Hệ Gợi ý",
            "skill_domain": "nlp_cv",
            "questions": [
                {
                    "id": "q1",
                    "question": "(Bài 5.1) Với ảnh vuông cạnh W=28, kernel K=3, padding P=1 và stride S=1, chiều rộng đầu ra của lớp Conv2D là bao nhiêu?",
                    "options": ["14", "26", "28", "30"],
                    "correct_index": 2,
                    "explanation": "Áp dụng công thức floor((28 - 3 + 2*1)/1) + 1 = 28 (same padding giữ nguyên kích thước ảnh).",
                },
                {
                    "id": "q2",
                    "question": "(Bài 5.2) Giá trị IoU giữa hai bounding box không giao nhau bằng bao nhiêu?",
                    "options": ["-1.0", "0.0", "0.5", "1.0"],
                    "correct_index": 1,
                    "explanation": "Khi hai khung không có phần giao, diện tích giao bằng 0 nên IoU = 0.0.",
                },
                {
                    "id": "q3",
                    "question": "(Bài 5.3) Trong TF-IDF, thành phần IDF làm giảm trọng số của loại từ nào?",
                    "options": [
                        "Từ hiếm chỉ xuất hiện trong một văn bản duy nhất",
                        "Từ phổ biến xuất hiện ở hầu hết các văn bản trong tập dữ liệu",
                        "Từ nằm ở đầu câu",
                        "Từ có độ dài lớn hơn 10 ký tự",
                    ],
                    "correct_index": 1,
                    "explanation": "Khi df(t) càng lớn (từ xuất hiện ở nhiều văn bản), log((1+N)/(1+df)) càng nhỏ, giúp giảm nhiễu của stop-words.",
                },
                {
                    "id": "q4",
                    "question": "(Bài 5.4) Điểm khác biệt chính của Adjusted Cosine Similarity so với Cosine thông thường trong Item-CF là gì?",
                    "options": [
                        "Trừ đi điểm trung bình đánh giá của từng người dùng (user mean-centering)",
                        "Chỉ tính trên các sản phẩm có giá trị 0",
                        "Nhân đôi điểm đánh giá của sản phẩm mới",
                        "Thay tích vô hướng bằng khoảng cách Manhattan",
                    ],
                    "correct_index": 0,
                    "explanation": "User mean-centering loại bỏ thiên lệch chấm điểm khắt khe hay dễ tính của từng người dùng.",
                },
            ],
        },
    },
    {
        "slug": "preprocessing-timeseries-mlops",
        "title": "Khóa 6: Dữ liệu, Chuỗi thời gian, MLOps & AI Công bằng",
        "description": "Xử lý dữ liệu số & phân loại (One-Hot, Embedding), K-Fold CV, chuỗi thời gian EMA/Lag, giám sát Data Drift (PSI) và kiểm tra tính công bằng trong Học máy (ML Fairness).",
        "level": "intermediate",
        "category": "Tiền xử lý & MLOps",
        "skill_domain": "preprocessing",
        "thumbnail_color": "from-sky-500 to-indigo-600",
        "estimated_hours": 3,
        "order_index": 6,
        "lessons": [
            {
                "slug": "feature-scaling-and-cv",
                "title": "Bài 6.1: Dữ liệu số: Chuẩn hóa Z-Score / Min-Max & K-Fold CV",
                "duration_minutes": 20,
                "order_index": 1,
                "skill_domain": "preprocessing",
                "video_url": "https://www.youtube.com/watch?v=Ic7fTsO9Auo",
                "video_title": "[ML-CB] Chương 1.3 (Code): Code Pipeline Machine Learning Cơ bản — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Đưa mọi thước đo về cùng vạch xuất phát)
Khi dự đoán giá nhà, cột `diện_tích` dao động quanh `50 - 200`, còn cột `số_phòng_ngủ` chỉ từ `1 - 5`. Nhiều thuật toán (Gradient Descent, KNN, K-Means, SVM) sẽ bị lệch hẳn về phía cột có con số lớn nếu bạn không **chuẩn hóa (Feature Scaling)** về cùng thang đo.

### 2. Z-Score Standardization vs Min-Max Normalization
- **Z-Score Standardization**: $z = \\frac{x - \\mu}{\\sigma}$ (đưa trung bình về $0$, độ lệch chuẩn về $1$; ít nhạy với ngoại lai vừa phải).
- **Min-Max Normalization**: $x' = \\frac{x - x_{\\min}}{x_{\\max} - x_{\\min}} \\in [0, 1]$.

### 3. Xử lý biên & K-Fold Cross-Validation
- **Cột hằng số**: Nếu một cột có mọi giá trị giống nhau ($\\sigma = 0$ hoặc $x_{\\max} = x_{\\min}$), gán ngay cột kết quả bằng `0.0` để không gặp `ZeroDivisionError` / `NaN`.
- **K-Fold Cross-Validation**: Thay vì chỉ chia Train/Val một lần dễ gặp may rủi, ta chia dữ liệu thành $K$ phần (thường $K=5$), lần lượt cho từng phần làm tập kiểm định và lấy trung bình điểm đánh giá.""",
                "code_example": """import numpy as np
X = np.array([[10.0, 5.0], [20.0, 5.0], [30.0, 5.0]])
mean = X.mean(axis=0, keepdims=True)
std = X.std(axis=0, keepdims=True)
X_scaled = np.where(std == 0, 0.0, (X - mean) / np.where(std == 0, 1.0, std))
print("Kết quả chuẩn hóa an toàn với cột hằng số:\\n", np.round(X_scaled, 3))""",
            },
            {
                "slug": "categorical-data-and-embeddings",
                "title": "Bài 6.2: Dữ liệu phân loại: One-Hot Encoding & Embedding",
                "duration_minutes": 20,
                "order_index": 2,
                "skill_domain": "preprocessing",
                "video_url": "https://www.youtube.com/watch?v=EFQp49IQx00",
                "video_title": "[ML-CB] Chương 2.7 (Code): Biến đổi Đặc trưng (Feature Engineering) — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Vì sao không nên gán Thành phố = 1, 2, 3?)
Dữ liệu bảng thực tế chứa rất nhiều cột chữ (dữ liệu phân loại — Categorical Data) như *Thành phố* (`Hà Nội`, `Đà Nẵng`, `TP.HCM`) hay *Loại hợp đồng*. Nếu gán số nguyên `Hà Nội = 1, Đà Nẵng = 2, TP.HCM = 3`, mô hình tuyến tính sẽ hiểu nhầm là `TP.HCM` lớn gấp 3 lần `Hà Nội` và `Hà Nội + Đà Nẵng = TP.HCM` — hoàn toàn vô nghĩa!

### 2. Hai phương pháp mã hóa chuẩn theo Google MLCC
- **One-Hot Encoding** (khi số nhãn nhỏ, vài chục nhãn): Tạo một vector nhị phân độ dài $V$ chỉ bật `1` tại đúng vị trí hạng mục tương ứng (`Hà Nội -> [1, 0, 0]`, `Đà Nẵng -> [0, 1, 0]`).
- **Feature Hashing & Embedding** (khi số nhãn lên tới hàng triệu ID sản phẩm hoặc từ vựng): Thay vì vector One-Hot thưa dài hàng triệu số `0`, **Embedding** nén mỗi đối tượng thành vector số thực dày đặc kích thước nhỏ (vd $64$ chiều) sao cho các sản phẩm hoặc từ đồng nghĩa nằm gần nhau trong không gian!

### 3. Feature Cross (Lai đặc trưng)
Kết hợp 2 cột phân loại (ví dụ `[Vĩ độ đã chia ô] x [Kinh độ đã chia ô]`) giúp mô hình tuyến tính học được các vùng phi tuyến trên bản đồ một cách cực nhanh.

### 4. Lỗi thường gặp với nhãn lạ trên tập Test (`Unseen Categories`)
Tập Test ngoài đời có thể xuất hiện một thành phố chưa từng có trong tập Train. Khi dùng Scikit-learn, hãy đặt `OneHotEncoder(handle_unknown="ignore")` để không bị sập pipeline.""",
                "code_example": """import pandas as pd

df = pd.DataFrame({
    "city": ["Ha Noi", "Da Nang", "TP HCM", "Ha Noi"],
    "price": [4.2, 3.1, 5.5, 4.0],
})
encoded = pd.get_dummies(df, columns=["city"], dtype=int)
print("Sau khi One-Hot Encoding:")
print(encoded)""",
            },
            {
                "slug": "time-series-ema-lags",
                "title": "Bài 6.3: Chuỗi thời gian: Trung bình trượt EMA & Đặc trưng Độ trễ",
                "duration_minutes": 20,
                "order_index": 3,
                "skill_domain": "preprocessing",
                "video_url": "https://www.youtube.com/watch?v=Q3id37jFCKY",
                "video_title": "[ML-CB] Chương 2.6.2 (Code): Cài đặt Gradient Descent & Momentum (EMA) — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Ưu tiên tín hiệu mới nhất)
Trong dữ liệu chứng khoán, lưu lượng truy cập web hay nhiệt độ theo ngày, ngày hôm qua luôn có sức ảnh hưởng mạnh hơn ngày cách đây 1 tháng. Đồng thời, chính bộ tối ưu **Momentum** trong Deep Learning cũng dùng cơ chế trung bình trượt hàm mũ (**EMA**) này để làm mượt hướng đi của Gradient!

### 2. Công thức EMA & Lag Features
- **Exponential Moving Average (EMA)**:
  $$S_0 = x_0, \\quad S_t = \\alpha x_t + (1 - \\alpha) S_{t-1}, \\quad \\alpha \\in (0, 1]$$
  Khi $\\alpha$ càng gần `1`, EMA bám sát biến động tức thời; khi $\\alpha$ nhỏ (vd `0.1`), đường EMA rất mượt để lọc nhiễu.
- **Lag Features (Đặc trưng độ trễ)**: Biến đổi chuỗi 1D `[10, 12, 15, 14, 18]` thành bảng supervised mà mỗi dòng tại bước $t$ chứa $[x_{t-1}, x_{t-2}, \\dots, x_{t-L}]$ làm đầu vào cho mô hình dự báo $x_t$.

### 3. Mẹo chia Train/Test cho chuỗi thời gian
**Không bao giờ xáo trộn ngẫu nhiên (`shuffle`)** dữ liệu chuỗi thời gian! Phải luôn dùng dữ liệu quá khứ làm Train và đoạn tương lai làm Test.""",
                "code_example": """import numpy as np
x = np.array([10., 12., 15., 14., 18.])
alpha = 0.5
ema = [x[0]]
for v in x[1:]:
    ema.append(alpha * v + (1 - alpha) * ema[-1])
print("EMA (alpha=0.5):", np.round(ema, 2))""",
            },
            {
                "slug": "mlops-data-drift-psi",
                "title": "Bài 6.4: Giám sát Mô hình Production: Data Drift (PSI) & ROC-AUC",
                "duration_minutes": 20,
                "order_index": 4,
                "skill_domain": "evaluation",
                "video_url": "https://www.youtube.com/watch?v=xlMHDZfPrSA",
                "video_title": "[ML-CB] Chương 2.10 (Code): Linear Regression, Ridge và Lasso với Scikit-learn — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Khi thế giới ngoài đời thay đổi)
Một mô hình dự báo hành vi mua sắm được huấn luyện từ dữ liệu trước dịch hay trước lạm phát có thể bỗng dưng dự đoán sai hàng loạt sau 6 tháng triển khai (Production), dù code không hề có bug! Hiện tượng dữ liệu đầu vào thực tế trôi lệch khỏi phân phối lúc huấn luyện gọi là **Data Drift**.

### 2. Chỉ số PSI (Population Stability Index)
Chia dải giá trị thành $B$ khoảng (bins), gọi $E_i$ là tỷ lệ mẫu trong tập gốc (Expected) và $A_i$ là tỷ lệ mẫu hiện tại (Actual) rơi vào bin $i$:
$$\\text{PSI} = \\sum_{i=1}^{B} (A_i - E_i) \\cdot \\ln\\left(\\frac{A_i}{E_i}\\right)$$
- $\\text{PSI} < 0.1$: Dữ liệu ổn định, an toàn.
- $0.1 \\le \\text{PSI} < 0.25$: Có dịch chuyển nhẹ, cần theo dõi thêm.
- $\\text{PSI} \\ge 0.25$: Drift nghiêm trọng -> Cần cảnh báo và huấn luyện lại mô hình!

### 3. Mẹo lập trình tránh log(0) khi tính PSI
Nếu một bin không có mẫu nào ($E_i = 0$ hoặc $A_i = 0$), luôn kẹp xác suất tối thiểu bằng `eps = 1e-4` (`np.clip(p, 1e-4, None)`) trước khi lấy `np.log(A / E)`.""",
                "code_example": """import numpy as np
expected = np.array([0.2, 0.3, 0.3, 0.2])
actual = np.array([0.05, 0.15, 0.4, 0.4])
psi = np.sum((actual - expected) * np.log(actual / expected))
print(f"PSI = {psi:.4f} ->", "Cảnh báo Drift!" if psi >= 0.25 else "Ổn định")""",
            },
            {
                "slug": "ml-fairness-and-bias",
                "title": "Bài 6.5: Tính công bằng & Thiên vị trong Học máy (ML Fairness)",
                "duration_minutes": 20,
                "order_index": 5,
                "skill_domain": "evaluation",
                "video_url": "https://www.youtube.com/watch?v=xzR1CCKWNiQ",
                "video_title": "[ML-CB] Chương 5.3: Tổng kết & Gợi ý Lộ trình Học máy Thực tế — Học AI Cùng Tài!",
                "content_md": """### 1. Trực giác dễ hiểu (Khi Accuracy tổng thể đẹp nhưng bất công với nhóm thiểu số)
Một hệ thống AI xét duyệt hồ sơ vay vốn hoặc chẩn đoán bệnh có thể đạt **94% Accuracy chung**, nhưng lại đạt **98% trên nhóm A** và chỉ **62% trên nhóm B** nếu nhóm B có ít dữ liệu lịch sử hơn. Theo Google ML Crash Course, kiểm tra tính công bằng (**ML Fairness**) là bước bắt buộc trước khi đưa mô hình ra thực tế.

### 2. Các nguồn gây thiên vị phổ biến & Ngộ nhận hay gặp
- **Thiên vị chọn mẫu (Selection Bias)** & **Thiên vị báo cáo (Reporting Bias)**: Dữ liệu thu thập không đại diện đều cho toàn dân số.
- **Ngộ nhận "Chỉ cần xóa cột Giới tính/Khu vực là công bằng"**: Sai! Các cột khác (như mã bưu điện, thu nhập, trường học) đóng vai trò **biến đại diện (Proxy)** ngầm khôi phục lại thuộc tính nhạy cảm đó.

### 3. Đo lường & Kiểm toán theo phân nhóm (Subgroup Auditing)
- **Equal Opportunity**: Tỷ lệ bắt trúng đúng ($\\text{TPR} = \\frac{TP}{TP + FN}$) phải xấp xỉ đồng đều giữa các nhóm khác nhau.
- **Cách kiểm tra thực tế**: Luôn tách bảng đánh giá Confusion Matrix theo từng phân nhóm trước khi deploy và điều chỉnh ngưỡng dự đoán hoặc bổ sung dữ liệu cân bằng nếu thấy chênh lệch lớn.""",
                "code_example": """import numpy as np

# Kiểm toán công bằng (Equal Opportunity / TPR) giữa 2 nhóm khách hàng
y_true = np.array([1, 1, 1, 0, 1, 1, 1, 0])
y_pred = np.array([1, 1, 1, 0, 1, 0, 0, 0])
group  = np.array(["A", "A", "A", "A", "B", "B", "B", "B"])

for g in ["A", "B"]:
    mask = (group == g) & (y_true == 1)
    tpr = np.mean(y_pred[mask] == 1)
    print(f"Nhóm {g} - True Positive Rate (Recall): {tpr*100:.1f}%")""",
            },
        ],
        "quiz": {
            "title": "Kiểm tra Khóa 6: Dữ liệu, Chuỗi thời gian, MLOps & AI Công bằng",
            "skill_domain": "preprocessing",
            "questions": [
                {
                    "id": "q1",
                    "question": "(Bài 6.1) Khi chuẩn hóa Z-Score một cột mà tất cả phần tử đều giống hệt nhau (std = 0), cách xử lý đúng là gì?",
                    "options": [
                        "Để nguyên giá trị NaN",
                        "Xóa toàn bộ hàng dữ liệu",
                        "Gán giá trị chuẩn hóa của cột đó bằng 0.0 để tránh chia cho 0",
                        "Cộng thêm 1000 vào cột đó",
                    ],
                    "correct_index": 2,
                    "explanation": "Cột hằng số có độ lệch chuẩn bằng 0 nên mọi điểm đều nằm tại giá trị trung bình (z = 0.0).",
                },
                {
                    "id": "q2",
                    "question": "(Bài 6.2) Vì sao không nên mã hóa tên 3 thành phố thành 1, 2, 3 khi đưa vào Hồi quy Tuyến tính?",
                    "options": [
                        "Vì mô hình sẽ hiểu nhầm có quan hệ thứ tự và khoảng cách toán học (TP.HCM gấp 3 Hà Nội)",
                        "Vì NumPy không tính được số nguyên",
                        "Vì One-Hot Encoding tốn ít bộ nhớ hơn khi có 1 triệu ID",
                        "Vì Scikit-learn chỉ chấp nhận chữ cái viết thường",
                    ],
                    "correct_index": 0,
                    "explanation": "Các nhãn danh nghĩa không có thứ tự số học; nên dùng One-Hot Encoding (ít nhãn) hoặc Embedding (nhiều nhãn).",
                },
                {
                    "id": "q3",
                    "question": "(Bài 6.3) Trong công thức EMA S_t = alpha * x_t + (1 - alpha) * S_{t-1}, khi alpha càng gần 1 thì đường EMA phản ứng như thế nào?",
                    "options": [
                        "Bám sát nhanh hơn theo biến động mới nhất của x_t",
                        "Trở nên phẳng lì, bỏ qua giá trị mới",
                        "Luôn bằng 0",
                        "Bị trễ nhiều hơn so với alpha = 0.05",
                    ],
                    "correct_index": 0,
                    "explanation": "alpha lớn đặt trọng số cao cho quan sát mới x_t nên bám sát tín hiệu tức thời hơn.",
                },
                {
                    "id": "q4",
                    "question": "(Bài 6.4) Theo quy ước MLOps phổ biến, ngưỡng PSI >= 0.25 báo hiệu điều gì?",
                    "options": [
                        "Dữ liệu hoàn toàn ổn định, không có thay đổi",
                        "Có sự dịch chuyển phân phối (Data Drift) nghiêm trọng, nên kích hoạt tái huấn luyện",
                        "Mô hình đạt 100% Accuracy",
                        "Thiếu nhãn y_true",
                    ],
                    "correct_index": 1,
                    "explanation": "PSI >= 0.25 chỉ ra phân phối thực tế đã sai khác đáng kể so với tập huấn luyện.",
                },
                {
                    "id": "q5",
                    "question": "(Bài 6.5) Vì sao chỉ xóa cột nhạy cảm (ví dụ giới tính hoặc mã vùng) vẫn chưa chắc đảm bảo mô hình AI công bằng?",
                    "options": [
                        "Vì các cột đặc trưng khác có thể đóng vai trò biến đại diện (proxy) phản ánh lại thông tin nhạy cảm đó",
                        "Vì Python sẽ tự động khôi phục lại cột đã xóa",
                        "Vì xóa cột luôn làm Accuracy đạt 100%",
                        "Vì Data Drift chỉ xảy ra khi giữ nguyên toàn bộ cột",
                    ],
                    "correct_index": 0,
                    "explanation": "Mô hình vẫn cần được kiểm toán chỉ số hiệu năng (TPR/FPR) trên từng phân nhóm dữ liệu.",
                },
            ],
        },
    },
]

EXTRA_TENSORTONIC_PROBLEMS = [
    # 11. Adam Optimizer Step
    {
        "slug": "adam-optimizer-step",
        "title": "Bộ tối ưu Adam (Adam Optimizer Step)",
        "difficulty": "intermediate",
        "category": "Tối ưu hóa",
        "skill_domain": "optimization",
        "course_slug": "math-and-optimization-ml",
        "lesson_slug": "gradient-descent-intuition",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 80,
        "order_index": 11,
        "description_md": """Cài đặt một bước cập nhật của thuật toán tối ưu **Adam** (Adaptive Moment Estimation) bằng NumPy.

### Công thức cập nhật ở bước $t \\ge 1$
1. Mô-men bậc nhất: $m_t = \\beta_1 m_{t-1} + (1 - \\beta_1) g_t$
2. Mô-men bậc hai: $v_t = \\beta_2 v_{t-1} + (1 - \\beta_2) g_t^2$
3. Hiệu chỉnh thiên lệch (bias correction):
   $$\\hat{m}_t = \\frac{m_t}{1 - \\beta_1^t}, \\quad \\hat{v}_t = \\frac{v_t}{1 - \\beta_2^t}$$
4. Cập nhật tham số:
   $$\\theta_t = \\theta_{t-1} - \\eta \\frac{\\hat{m}_t}{\\sqrt{\\hat{v}_t} + \\epsilon}$$

### Yêu cầu
Viết hàm `adam_step(params, grads, m, v, t, lr=0.001, beta1=0.9, beta2=0.999, eps=1e-8)` trả về tuple `(new_params, new_m, new_v)`.""",
        "starter_code": """import numpy as np

def adam_step(params, grads, m, v, t: int, lr: float = 0.001, beta1: float = 0.9, beta2: float = 0.999, eps: float = 1e-8):
    params = np.asarray(params, dtype=np.float64)
    grads = np.asarray(grads, dtype=np.float64)
    m = np.asarray(m, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    # Viết bước cập nhật Adam ở đây
    pass
""",
        "solution_code": """import numpy as np

def adam_step(params, grads, m, v, t: int, lr: float = 0.001, beta1: float = 0.9, beta2: float = 0.999, eps: float = 1e-8):
    params = np.asarray(params, dtype=np.float64)
    grads = np.asarray(grads, dtype=np.float64)
    m = np.asarray(m, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    new_m = beta1 * m + (1.0 - beta1) * grads
    new_v = beta2 * v + (1.0 - beta2) * (grads ** 2)
    m_hat = new_m / (1.0 - (beta1 ** t))
    v_hat = new_v / (1.0 - (beta2 ** t))
    new_params = params - lr * m_hat / (np.sqrt(v_hat) + eps)
    return new_params, new_m, new_v
""",
        "hints": [
            "Đừng sửa trực tiếp (in-place) trên `params`, `m`, `v` đầu vào; hãy trả về các mảng mới.",
            "Chú ý sử dụng `t` (1-indexed) cho lũy thừa `beta1 ** t` và `beta2 ** t`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử bước t=1 với vector 1D",
                "is_hidden": False,
                "weight": 35,
                "code": "p = np.array([1.0, -2.0]); g = np.array([0.5, -0.5]); m = np.zeros(2); v = np.zeros(2); np_new, nm, nv = adam_step(p, g, m, v, t=1, lr=0.1); assert np.allclose(nm, [0.05, -0.05]); assert np.allclose(nv, [0.00025, 0.00025]); assert np.allclose(np_new, [0.9, -1.9], atol=1e-5)",
            },
            {
                "name": "Hội tụ cực tiểu qua nhiều bước trên ma trận 2D",
                "is_hidden": False,
                "weight": 35,
                "code": "p = np.array([[3.0, -4.0]]); m = np.zeros_like(p); v = np.zeros_like(p)\nfor step in range(1, 151):\n    g = 2.0 * p\n    p, m, v = adam_step(p, g, m, v, t=step, lr=0.1)\nassert np.allclose(p, 0.0, atol=0.05)",
            },
            {
                "name": "Kiểm thử gradient bằng 0 không gây NaN",
                "is_hidden": True,
                "weight": 30,
                "code": "p = np.array([2.0]); g = np.array([0.0]); np_new, nm, nv = adam_step(p, g, np.zeros(1), np.zeros(1), t=1); assert np.isfinite(np_new).all() and np.allclose(np_new, [2.0])",
            },
        ],
    },
    # 12. Binary Focal Loss
    {
        "slug": "focal-loss-binary",
        "title": "Hàm mất mát Binary Focal Loss (Dữ liệu Mất cân bằng)",
        "difficulty": "intermediate",
        "category": "Hàm mất mát",
        "skill_domain": "optimization",
        "course_slug": "math-and-optimization-ml",
        "lesson_slug": "gradient-descent-intuition",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 80,
        "order_index": 12,
        "description_md": """Focal Loss giải quyết bài toán mất cân bằng lớp nghiêm trọng bằng cách giảm trọng số của các mẫu dễ đoán đúng.

### Công thức Binary Focal Loss
Với xác suất dự đoán $p \\in (0, 1)$ (clip trong $[10^{-15}, 1 - 10^{-15}]$) và nhãn $y \\in \\{0, 1\\}$:
- $p_t = p$ nếu $y = 1$, ngược lại $p_t = 1 - p$
- $\\alpha_t = \\alpha$ nếu $y = 1$, ngược lại $\\alpha_t = 1 - \\alpha$
$$\\text{FL}(p_t) = -\\alpha_t (1 - p_t)^{\\gamma} \\log(p_t)$$

Viết hàm `binary_focal_loss(y_true, y_prob, alpha=0.25, gamma=2.0)` trả về giá trị trung bình (`float`).""",
        "starter_code": """import numpy as np

def binary_focal_loss(y_true, y_prob, alpha: float = 0.25, gamma: float = 2.0) -> float:
    y_true = np.asarray(y_true, dtype=np.float64)
    y_prob = np.asarray(y_prob, dtype=np.float64)
    # Viết cài đặt Binary Focal Loss ở đây
    pass
""",
        "solution_code": """import numpy as np

def binary_focal_loss(y_true, y_prob, alpha: float = 0.25, gamma: float = 2.0) -> float:
    y_true = np.asarray(y_true, dtype=np.float64)
    y_prob = np.clip(np.asarray(y_prob, dtype=np.float64), 1e-15, 1.0 - 1e-15)
    p_t = np.where(y_true == 1.0, y_prob, 1.0 - y_prob)
    alpha_t = np.where(y_true == 1.0, alpha, 1.0 - alpha)
    loss = -alpha_t * ((1.0 - p_t) ** gamma) * np.log(p_t)
    return float(np.mean(loss))
""",
        "hints": [
            "Dùng `np.where(y_true == 1.0, ...)` để tính vector `p_t` và `alpha_t`.",
            "Khi `gamma == 0` và `alpha == 0.5`, Focal Loss tỷ lệ với Binary Cross-Entropy chuẩn.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử giá trị Focal Loss chuẩn",
                "is_hidden": False,
                "weight": 35,
                "code": "val = binary_focal_loss(np.array([1, 0]), np.array([0.9, 0.2]), alpha=0.25, gamma=2.0); exp = 0.5 * (-0.25*(0.1**2)*np.log(0.9) - 0.75*(0.2**2)*np.log(0.8)); assert np.isclose(val, exp, atol=1e-6)",
            },
            {
                "name": "Mẫu dễ đoán bị giảm phạt mạnh hơn mẫu khó",
                "is_hidden": False,
                "weight": 35,
                "code": "easy = binary_focal_loss([1], [0.95], alpha=0.5, gamma=2.0); hard = binary_focal_loss([1], [0.2], alpha=0.5, gamma=2.0); assert hard > 10 * easy",
            },
            {
                "name": "Ổn định số khi xác suất bằng 0.0 hoặc 1.0",
                "is_hidden": True,
                "weight": 30,
                "code": "val = binary_focal_loss([1, 0], [1.0, 0.0]); assert np.isfinite(val) and val < 1e-6",
            },
        ],
    },
    # 13. InfoNCE Contrastive Loss
    {
        "slug": "info-nce-loss",
        "title": "Hàm mất mát Tương phản InfoNCE (Contrastive Learning / CLIP)",
        "difficulty": "advanced",
        "category": "Hàm mất mát",
        "skill_domain": "deep_learning",
        "course_slug": "neural-networks-and-transformers",
        "lesson_slug": "activation-relu-and-backprop",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra", "deep_learning"],
        "xp_reward": 110,
        "order_index": 13,
        "description_md": """InfoNCE là hàm mất mát nền tảng của Học tự giám sát (SimCLR, CLIP). Cho batch $N$ cặp `(query[i], keys[i])` là cặp dương (positive pair), các cặp `j != i` là cặp âm (negative pairs).

### Công thức
1. Chuẩn hóa $L_2$ từng vector hàng của `query` shape `(N, D)` và `keys` shape `(N, D)`.
2. Tính ma trận logits độ tương đồng Cosine chia nhiệt độ $\\tau$:
   $$L_{i, j} = \\frac{\\hat{q}_i \\cdot \\hat{k}_j}{\\tau}$$
3. Nhãn đúng cho hàng $i$ chính là chỉ số $i$ trên đường chéo chính. Trả về Cross-Entropy trung bình trên $N$ hàng (`float`).""",
        "starter_code": """import numpy as np

def info_nce_loss(query: np.ndarray, keys: np.ndarray, temperature: float = 0.07) -> float:
    query = np.asarray(query, dtype=np.float64)
    keys = np.asarray(keys, dtype=np.float64)
    # Viết cài đặt InfoNCE Loss ở đây
    pass
""",
        "solution_code": """import numpy as np

def info_nce_loss(query: np.ndarray, keys: np.ndarray, temperature: float = 0.07) -> float:
    query = np.asarray(query, dtype=np.float64)
    keys = np.asarray(keys, dtype=np.float64)
    q_norm = query / np.maximum(np.linalg.norm(query, axis=1, keepdims=True), 1e-12)
    k_norm = keys / np.maximum(np.linalg.norm(keys, axis=1, keepdims=True), 1e-12)
    logits = (q_norm @ k_norm.T) / float(temperature)
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp_l = np.exp(shifted)
    probs = exp_l / np.sum(exp_l, axis=1, keepdims=True)
    pos_probs = probs[np.arange(len(query)), np.arange(len(query))]
    return float(-np.mean(np.log(pos_probs + 1e-15)))
""",
        "hints": [
            "Nhớ chuẩn hóa L2 từng hàng trước khi nhân ma trận `q_norm @ k_norm.T`.",
            "Dùng Log-Sum-Exp / trừ max theo từng hàng trước khi lấy `exp` để ổn định với `temperature` nhỏ.",
        ],
        "test_cases": [
            {
                "name": "Cặp dương khớp hoàn toàn cho loss rất nhỏ",
                "is_hidden": False,
                "weight": 35,
                "code": "q = np.eye(4); k = np.eye(4); loss = info_nce_loss(q, k, temperature=0.1); assert loss < 0.01",
            },
            {
                "name": "Vector bất biến tỷ lệ do chuẩn hóa Cosine",
                "is_hidden": False,
                "weight": 35,
                "code": "rng = np.random.default_rng(3); q = rng.normal(size=(5, 8)); k = rng.normal(size=(5, 8)); l1 = info_nce_loss(q, k, 0.2); l2 = info_nce_loss(q * 10.0, k * 0.5, 0.2); assert np.isclose(l1, l2, atol=1e-6)",
            },
            {
                "name": "Cặp dương lệch hướng có loss cao hơn cặp khớp",
                "is_hidden": True,
                "weight": 30,
                "code": "q = np.array([[1., 0.], [0., 1.]]); k_good = q.copy(); k_bad = -q.copy(); assert info_nce_loss(q, k_bad, 0.5) > info_nce_loss(q, k_good, 0.5)",
            },
        ],
    },
    # 14. Z-Score & Min-Max Standardization
    {
        "slug": "zscore-and-minmax",
        "title": "Chuẩn hóa đặc trưng Z-Score & Min-Max Scaling",
        "difficulty": "beginner",
        "category": "Tiền xử lý",
        "skill_domain": "preprocessing",
        "course_slug": "preprocessing-timeseries-mlops",
        "lesson_slug": "feature-scaling-and-cv",
        "dataset_slug": None,
        "prerequisites": [],
        "xp_reward": 50,
        "order_index": 14,
        "description_md": """Viết hai hàm chuẩn hóa dữ liệu theo cột (`axis=0`) trên ma trận 2D `X`:
1. `zscore_standardize(X)`: trả về $(X - \\mu) / \\sigma$. Nếu một cột có độ lệch chuẩn $\\sigma = 0$, cột đó trả về `0.0`.
2. `minmax_scale(X)`: đưa mỗi cột về $[0, 1]$ theo công thức $(X - X_{\\min}) / (X_{\\max} - X_{\\min})$. Nếu $X_{\\max} - X_{\\min} = 0$, cột đó trả về `0.0`.""",
        "starter_code": """import numpy as np

def zscore_standardize(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    pass

def minmax_scale(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    pass
""",
        "solution_code": """import numpy as np

def zscore_standardize(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    mean = np.mean(X, axis=0, keepdims=True)
    std = np.std(X, axis=0, keepdims=True)
    safe_std = np.where(std == 0.0, 1.0, std)
    out = (X - mean) / safe_std
    return np.where(std == 0.0, 0.0, out)

def minmax_scale(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    x_min = np.min(X, axis=0, keepdims=True)
    x_max = np.max(X, axis=0, keepdims=True)
    rng = x_max - x_min
    safe_rng = np.where(rng == 0.0, 1.0, rng)
    out = (X - x_min) / safe_rng
    return np.where(rng == 0.0, 0.0, out)
""",
        "hints": [
            "Dùng `np.where(std == 0, 1.0, std)` khi chia rồi đặt lại bằng `0.0` tại cột hằng số để tránh `NaN`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử Z-Score mean=0, std=1",
                "is_hidden": False,
                "weight": 35,
                "code": "X = np.array([[1., 10.], [2., 20.], [3., 30.]]); Z = zscore_standardize(X); assert np.allclose(Z.mean(axis=0), 0.0) and np.allclose(Z.std(axis=0), 1.0)",
            },
            {
                "name": "Kiểm thử Min-Max nằm trong [0, 1]",
                "is_hidden": False,
                "weight": 35,
                "code": "X = np.array([[2., -5.], [6., 0.], [10., 5.]]); M = minmax_scale(X); assert np.allclose(M.min(axis=0), 0.0) and np.allclose(M.max(axis=0), 1.0)",
            },
            {
                "name": "Cột hằng số không sinh NaN",
                "is_hidden": True,
                "weight": 30,
                "code": "X = np.array([[5., 1.], [5., 3.], [5., 5.]]); Z = zscore_standardize(X); M = minmax_scale(X); assert np.allclose(Z[:, 0], 0.0) and np.allclose(M[:, 0], 0.0) and np.isfinite(Z).all() and np.isfinite(M).all()",
            },
        ],
    },
    # 15. K-Fold Split
    {
        "slug": "kfold-stratified-split",
        "title": "Chia tập Kiểm định chéo K-Fold Cross-Validation",
        "difficulty": "beginner",
        "category": "Tiền xử lý",
        "skill_domain": "preprocessing",
        "course_slug": "preprocessing-timeseries-mlops",
        "lesson_slug": "feature-scaling-and-cv",
        "dataset_slug": None,
        "prerequisites": [],
        "xp_reward": 55,
        "order_index": 15,
        "description_md": """Viết hàm `kfold_split(n_samples, k=5, shuffle=True, seed=42)` trả về danh sách `k` cặp chỉ số `(train_idx, val_idx)`.

### Yêu cầu
- Mỗi phần tử trong `range(n_samples)` xuất hiện **đúng 1 lần** trong tập các `val_idx` và không bao giờ trùng giữa `train_idx` và `val_idx`.
- Các fold có kích thước cân bằng nhất có thể (chênh nhau tối đa 1 phần tử).
- Nếu `shuffle=True`, xáo trộn bằng `np.random.default_rng(seed).permutation(n_samples)` trước khi chia bằng `np.array_split`.""",
        "starter_code": """import numpy as np

def kfold_split(n_samples: int, k: int = 5, shuffle: bool = True, seed: int = 42):
    # Trả về list gồm k tuple (train_idx, val_idx)
    pass
""",
        "solution_code": """import numpy as np

def kfold_split(n_samples: int, k: int = 5, shuffle: bool = True, seed: int = 42):
    indices = np.arange(n_samples)
    if shuffle:
        rng = np.random.default_rng(seed)
        indices = rng.permutation(n_samples)
    folds = np.array_split(indices, k)
    splits = []
    for i in range(k):
        val_idx = folds[i]
        train_idx = np.concatenate([folds[j] for j in range(k) if j != i])
        splits.append((train_idx, val_idx))
    return splits
""",
        "hints": [
            "`np.array_split(indices, k)` tự động chia đều mảng ngay cả khi `n_samples` không chia hết cho `k`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm tra số lượng fold và tính rời nhau",
                "is_hidden": False,
                "weight": 40,
                "code": "splits = kfold_split(12, k=5, shuffle=True, seed=42); assert len(splits) == 5; all_val = np.concatenate([v for _, v in splits]); assert len(all_val) == 12 and set(all_val.tolist()) == set(range(12))",
            },
            {
                "name": "Không giao nhau giữa train và val trong từng fold",
                "is_hidden": False,
                "weight": 30,
                "code": "for tr, va in kfold_split(17, k=4): assert len(set(tr.tolist()) & set(va.tolist())) == 0 and len(tr) + len(va) == 17",
            },
            {
                "name": "Tái lập kết quả khi shuffle=True cùng seed",
                "is_hidden": True,
                "weight": 30,
                "code": "s1 = kfold_split(20, 5, True, 7); s2 = kfold_split(20, 5, True, 7); assert all(np.array_equal(a[1], b[1]) for a, b in zip(s1, s2))",
            },
        ],
    },
    # 16. Time-Series EMA & Lag Features
    {
        "slug": "exponential-moving-average",
        "title": "Chuỗi thời gian: EMA & Tạo Đặc trưng Độ trễ (Lag Features)",
        "difficulty": "beginner",
        "category": "Chuỗi thời gian",
        "skill_domain": "preprocessing",
        "course_slug": "preprocessing-timeseries-mlops",
        "lesson_slug": "time-series-ema-lags",
        "dataset_slug": None,
        "prerequisites": [],
        "xp_reward": 60,
        "order_index": 16,
        "description_md": """Cài đặt hai hàm xử lý chuỗi thời gian cơ bản:
1. `exponential_moving_average(values, alpha)`:
   - $S_0 = x_0$, $S_t = \\alpha x_t + (1 - \\alpha) S_{t-1}$ với $t \\ge 1$.
   - Trả về mảng `np.ndarray` cùng độ dài với `values`.
2. `create_lag_features(values, lags)`:
   - Từ chuỗi 1D độ dài $N$, tạo ma trận đặc trưng độ trễ shape `(N - lags, lags)` trong đó hàng thứ $i$ (ứng với thời điểm $t = i + \\text{lags}$) chứa `[values[t-1], values[t-2], ..., values[t-lags]]`.""",
        "starter_code": """import numpy as np

def exponential_moving_average(values, alpha: float) -> np.ndarray:
    pass

def create_lag_features(values, lags: int) -> np.ndarray:
    pass
""",
        "solution_code": """import numpy as np

def exponential_moving_average(values, alpha: float) -> np.ndarray:
    arr = np.asarray(values, dtype=np.float64)
    if len(arr) == 0:
        return arr.copy()
    ema = np.empty_like(arr)
    ema[0] = arr[0]
    for t in range(1, len(arr)):
        ema[t] = alpha * arr[t] + (1.0 - alpha) * ema[t - 1]
    return ema

def create_lag_features(values, lags: int) -> np.ndarray:
    arr = np.asarray(values, dtype=np.float64)
    n = len(arr)
    out = np.empty((n - lags, lags), dtype=np.float64)
    for t in range(lags, n):
        for k in range(1, lags + 1):
            out[t - lags, k - 1] = arr[t - k]
    return out
""",
        "hints": [
            "Với `create_lag_features([10, 20, 30, 40], lags=2)`: hàng 0 (t=2) là `[20, 10]`, hàng 1 (t=3) là `[30, 20]`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử EMA chuẩn",
                "is_hidden": False,
                "weight": 35,
                "code": "res = exponential_moving_average([10.0, 20.0, 30.0], alpha=0.5); assert np.allclose(res, [10.0, 15.0, 22.5])",
            },
            {
                "name": "Kiểm thử ma trận Lag Features",
                "is_hidden": False,
                "weight": 35,
                "code": "X_lag = create_lag_features([1, 2, 3, 4, 5], lags=2); assert X_lag.shape == (3, 2); assert np.allclose(X_lag, [[2, 1], [3, 2], [4, 3]])",
            },
            {
                "name": "Kiểm thử biên alpha = 1.0 giữ nguyên chuỗi",
                "is_hidden": True,
                "weight": 30,
                "code": "v = np.array([3.0, 7.0, 2.0, 9.0]); assert np.allclose(exponential_moving_average(v, 1.0), v)",
            },
        ],
    },
    # 17. Data Drift Detection (PSI)
    {
        "slug": "data-drift-psi",
        "title": "MLOps: Phát hiện Data Drift bằng Chỉ số PSI",
        "difficulty": "intermediate",
        "category": "MLOps",
        "skill_domain": "evaluation",
        "course_slug": "preprocessing-timeseries-mlops",
        "lesson_slug": "mlops-data-drift-psi",
        "dataset_slug": None,
        "prerequisites": ["supervised_ml"],
        "xp_reward": 85,
        "order_index": 17,
        "description_md": """Cài đặt hàm `calculate_psi(expected, actual, bins=10, eps=1e-6)` tính **Population Stability Index (PSI)** để phát hiện dịch chuyển phân phối dữ liệu trên Production.

### Quy trình
1. Chia khoảng giá trị của `expected` thành `bins` khoảng đều nhau (hoặc theo phân vị) từ `min` đến `max` của `expected` (nới rộng hai biên thành `-np.inf` và `+np.inf` để bao phủ toàn bộ giá trị ngoại lai trong `actual`).
2. Tính tỷ lệ phần tử rơi vào từng bin $E_i$ (trên `expected`) và $A_i$ (trên `actual`), thay giá trị 0 bằng `eps` (rồi chuẩn hóa lại hoặc cộng `eps` trực tiếp).
3. Tính tổng:
$$\\text{PSI} = \\sum_{i=1}^{\\text{bins}} (A_i - E_i) \\ln\\left(\\frac{A_i}{E_i}\\right)$$""",
        "starter_code": """import numpy as np

def calculate_psi(expected, actual, bins: int = 10, eps: float = 1e-6) -> float:
    expected = np.asarray(expected, dtype=np.float64)
    actual = np.asarray(actual, dtype=np.float64)
    # Viết cài đặt PSI ở đây
    pass
""",
        "solution_code": """import numpy as np

def calculate_psi(expected, actual, bins: int = 10, eps: float = 1e-6) -> float:
    expected = np.asarray(expected, dtype=np.float64)
    actual = np.asarray(actual, dtype=np.float64)
    edges = np.linspace(np.min(expected), np.max(expected), bins + 1)
    edges[0] = -np.inf
    edges[-1] = np.inf
    e_counts, _ = np.histogram(expected, bins=edges)
    a_counts, _ = np.histogram(actual, bins=edges)
    e_pct = np.maximum(e_counts / max(1, len(expected)), eps)
    a_pct = np.maximum(a_counts / max(1, len(actual)), eps)
    psi = np.sum((a_pct - e_pct) * np.log(a_pct / e_pct))
    return float(psi)
""",
        "hints": [
            "Đặt `edges[0] = -np.inf` và `edges[-1] = np.inf` để các điểm nằm ngoài khoảng huấn luyện của `actual` vẫn được đếm vào bin đầu/cuối.",
            "Dùng `np.maximum(..., eps)` tránh chia cho 0 hoặc `log(0)`.",
        ],
        "test_cases": [
            {
                "name": "Hai phân phối giống nhau có PSI xấp xỉ 0",
                "is_hidden": False,
                "weight": 35,
                "code": "rng = np.random.default_rng(42); x = rng.normal(0, 1, 500); y = rng.normal(0, 1, 500); assert calculate_psi(x, y) < 0.08",
            },
            {
                "name": "Phân phối dịch chuyển trung bình có PSI > 0.25 (Drift)",
                "is_hidden": False,
                "weight": 35,
                "code": "rng = np.random.default_rng(42); x = rng.normal(0, 1, 500); y_drift = rng.normal(2.5, 1, 500); assert calculate_psi(x, y_drift) > 0.25",
            },
            {
                "name": "PSI luôn không âm với dữ liệu đồng nhất",
                "is_hidden": True,
                "weight": 30,
                "code": "x = np.arange(100.0); assert np.isclose(calculate_psi(x, x), 0.0, atol=1e-6)",
            },
        ],
    },
    # 18. Decision Tree Gini Split
    {
        "slug": "decision-tree-gini-split",
        "title": "Cây Quyết định: Chỉ số Gini & Tìm Ngưỡng Chia Tối ưu",
        "difficulty": "intermediate",
        "category": "Học máy cổ điển",
        "skill_domain": "supervised_ml",
        "course_slug": "supervised-ml-and-evaluation",
        "lesson_slug": "data-pipeline-and-evaluation-metrics",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 85,
        "order_index": 18,
        "description_md": """Cài đặt hàm tính độ bất thuần khiết Gini và tìm phép chia tốt nhất cho một nút của Cây Quyết định (CART).

### Công thức
$$\\text{Gini}(y) = 1 - \\sum_{c} p_c^2$$
Độ lợi thông tin (Information Gain) khi chia theo ngưỡng `feature <= thresh`:
$$\\text{Gain} = \\text{Gini}(y) - \\left(\\frac{N_L}{N}\\text{Gini}(y_L) + \\frac{N_R}{N}\\text{Gini}(y_R)\\right)$$

### Yêu cầu
1. `gini_impurity(y) -> float`
2. `best_gini_split(X, y) -> tuple[int, float, float]` trả về `(best_feature_idx, best_threshold, best_gain)`.""",
        "starter_code": """import numpy as np

def gini_impurity(y) -> float:
    pass

def best_gini_split(X: np.ndarray, y: np.ndarray):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y)
    pass
""",
        "solution_code": """import numpy as np

def gini_impurity(y) -> float:
    y = np.asarray(y)
    if len(y) == 0:
        return 0.0
    _, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    return float(1.0 - np.sum(probs ** 2))

def best_gini_split(X: np.ndarray, y: np.ndarray):
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y)
    n, d = X.shape
    parent_gini = gini_impurity(y)
    best_feat, best_thresh, best_gain = 0, 0.0, -1.0

    for f in range(d):
        vals = np.unique(X[:, f])
        if len(vals) <= 1:
            continue
        thresholds = (vals[:-1] + vals[1:]) / 2.0
        for th in thresholds:
            left_mask = X[:, f] <= th
            right_mask = ~left_mask
            n_l, n_r = int(np.sum(left_mask)), int(np.sum(right_mask))
            if n_l == 0 or n_r == 0:
                continue
            weighted_gini = (n_l / n) * gini_impurity(y[left_mask]) + (n_r / n) * gini_impurity(y[right_mask])
            gain = parent_gini - weighted_gini
            if gain > best_gain:
                best_gain = float(gain)
                best_feat = f
                best_thresh = float(th)
    return best_feat, best_thresh, max(0.0, best_gain)
""",
        "hints": [
            "Dùng trung điểm giữa các giá trị duy nhất đã sắp xếp `(vals[:-1] + vals[1:]) / 2.0` làm ngưỡng ứng viên.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử gini_impurity thuần khiết và cân bằng",
                "is_hidden": False,
                "weight": 30,
                "code": "assert np.isclose(gini_impurity([1, 1, 1]), 0.0); assert np.isclose(gini_impurity([0, 1]), 0.5)",
            },
            {
                "name": "Tìm đúng feature và ngưỡng phân tách hoàn hảo",
                "is_hidden": False,
                "weight": 40,
                "code": "X = np.array([[1.0, 5.0], [2.0, 1.0], [10.0, 2.0], [12.0, 4.0]]); y = np.array([0, 0, 1, 1]); f, th, gain = best_gini_split(X, y); assert f == 0 and 2.0 <= th <= 10.0 and np.isclose(gain, 0.5)",
            },
            {
                "name": "Tìm phép chia đa lớp trên 3 nhãn",
                "is_hidden": True,
                "weight": 30,
                "code": "X = np.array([[0.0], [1.0], [5.0], [6.0], [10.0], [11.0]]); y = np.array([0, 0, 1, 1, 2, 2]); f, th, gain = best_gini_split(X, y); assert f == 0 and gain > 0.2",
            },
        ],
    },
    # 19. ROC Curve & AUC
    {
        "slug": "roc-auc-from-scratch",
        "title": "Đường cong ROC & Chỉ số ROC-AUC từ đầu",
        "difficulty": "intermediate",
        "category": "Đánh giá mô hình",
        "skill_domain": "evaluation",
        "course_slug": "preprocessing-timeseries-mlops",
        "lesson_slug": "mlops-data-drift-psi",
        "dataset_slug": None,
        "prerequisites": ["supervised_ml"],
        "xp_reward": 85,
        "order_index": 19,
        "description_md": """Cài đặt hàm `compute_roc_auc(y_true, y_scores)` bằng NumPy (không dùng `sklearn.metrics.roc_auc_score`).

### Yêu cầu
- `y_true`: mảng nhị phân `0/1`.
- `y_scores`: điểm xác suất hoặc logit dự đoán cho lớp `1`.
- Sắp xếp giảm dần theo `y_scores`, tính tích lũy `TPR` và `FPR` qua từng ngưỡng (bắt đầu từ `(0.0, 0.0)` và kết thúc tại `(1.0, 1.0)`).
- Tính diện tích dưới đường cong `AUC` bằng quy tắc hình thang (`np.trapezoid(tpr, fpr)`).
- **Trả về:** `(fpr, tpr, auc)`.""",
        "starter_code": """import numpy as np

def compute_roc_auc(y_true, y_scores):
    y_true = np.asarray(y_true, dtype=int)
    y_scores = np.asarray(y_scores, dtype=np.float64)
    # Viết cài đặt ROC-AUC ở đây
    pass
""",
        "solution_code": """import numpy as np

def compute_roc_auc(y_true, y_scores):
    y_true = np.asarray(y_true, dtype=int)
    y_scores = np.asarray(y_scores, dtype=np.float64)
    order = np.argsort(-y_scores, kind="mergesort")
    y_sorted = y_true[order]
    scores_sorted = y_scores[order]

    total_pos = float(np.sum(y_true == 1))
    total_neg = float(np.sum(y_true == 0))

    distinct_idx = np.where(np.diff(scores_sorted))[0]
    threshold_idxs = np.r_[distinct_idx, len(y_sorted) - 1]

    tps = np.cumsum(y_sorted)[threshold_idxs]
    fps = (1 + threshold_idxs) - tps

    fpr = np.r_[0.0, fps / max(1.0, total_neg)]
    tpr = np.r_[0.0, tps / max(1.0, total_pos)]
    auc = float(np.trapezoid(tpr, fpr))
    return fpr, tpr, auc
""",
        "hints": [
            "Gộp các mẫu có cùng `y_scores` bằng `np.where(np.diff(scores_sorted))[0]` trước khi tính hình thang để xử lý đúng trường hợp điểm bằng nhau.",
            "NumPy 2.x dùng `np.trapezoid(tpr, fpr)` để tính tích phân hình thang.",
        ],
        "test_cases": [
            {
                "name": "Phân tách hoàn hảo đạt AUC = 1.0",
                "is_hidden": False,
                "weight": 35,
                "code": "fpr, tpr, auc = compute_roc_auc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]); assert np.isclose(auc, 1.0) and fpr[0] == 0.0 and tpr[-1] == 1.0",
            },
            {
                "name": "Đối chiếu chính xác với scikit-learn roc_auc_score",
                "is_hidden": False,
                "weight": 35,
                "code": "from sklearn.metrics import roc_auc_score; y = [0, 1, 0, 1, 1, 0, 1, 0]; s = [0.1, 0.4, 0.35, 0.8, 0.6, 0.2, 0.9, 0.5]; _, _, auc = compute_roc_auc(y, s); assert np.isclose(auc, roc_auc_score(y, s), atol=1e-6)",
            },
            {
                "name": "Trường hợp có các điểm dự đoán trùng nhau",
                "is_hidden": True,
                "weight": 30,
                "code": "from sklearn.metrics import roc_auc_score; y = [0, 1, 0, 1]; s = [0.5, 0.5, 0.2, 0.9]; _, _, auc = compute_roc_auc(y, s); assert np.isclose(auc, roc_auc_score(y, s), atol=1e-6)",
            },
        ],
    },
    # 20. TF-IDF Vectorizer
    {
        "slug": "tfidf-vectorizer-scratch",
        "title": "NLP: Bộ Vector hóa Văn bản TF-IDF từ đầu",
        "difficulty": "intermediate",
        "category": "NLP",
        "skill_domain": "nlp_cv",
        "course_slug": "nlp-cv-recsys-from-scratch",
        "lesson_slug": "tfidf-and-bleu-nlp",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 85,
        "order_index": 20,
        "description_md": """Cài đặt hàm `compute_tfidf(documents: list[str])` biến đổi danh sách văn bản thành ma trận TF-IDF chuẩn hóa $L_2$.

### Quy ước chuẩn
1. Tách từ bằng `.lower().split()`. Sắp xếp từ vựng theo thứ tự bảng chữ cái: `vocab = sorted(...)`.
2. $\\text{TF}(t, d) = \\frac{\\text{count}(t, d)}{\\text{len}(d)}$.
3. Smooth IDF: $\\text{IDF}(t) = \\ln\\left(\\frac{1 + N}{1 + \\text{df}(t)}\\right) + 1.0$.
4. Nhân $\\text{TF} \\times \\text{IDF}$, sau đó chuẩn hóa $L_2$ từng hàng (nếu norm = 0 giữ nguyên hàng 0).
5. **Trả về:** `(tfidf_matrix, vocab)` với `tfidf_matrix` shape `(N, V)`.""",
        "starter_code": """import numpy as np

def compute_tfidf(documents: list[str]):
    # Trả về (tfidf_matrix, vocab)
    pass
""",
        "solution_code": """import numpy as np

def compute_tfidf(documents: list[str]):
    tokenized = [doc.lower().split() for doc in documents]
    vocab = sorted({tok for doc in tokenized for tok in doc})
    word_to_idx = {w: i for i, w in enumerate(vocab)}
    n_docs = len(documents)
    n_vocab = len(vocab)

    tf = np.zeros((n_docs, n_vocab), dtype=np.float64)
    df = np.zeros(n_vocab, dtype=np.float64)
    for r, tokens in enumerate(tokenized):
        if not tokens:
            continue
        seen = set()
        for tok in tokens:
            c = word_to_idx[tok]
            tf[r, c] += 1.0
            seen.add(c)
        tf[r] /= len(tokens)
        for c in seen:
            df[c] += 1.0

    idf = np.log((1.0 + n_docs) / (1.0 + df)) + 1.0
    mat = tf * idf
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    safe_norms = np.where(norms == 0.0, 1.0, norms)
    mat = mat / safe_norms
    return mat, vocab
""",
        "hints": [
            "Dùng `sorted({tok for doc in tokenized for tok in doc})` để đảm bảo thứ tự từ vựng nhất quán.",
        ],
        "test_cases": [
            {
                "name": "Kiểm tra kích thước ma trận và chuẩn L2 mỗi hàng = 1",
                "is_hidden": False,
                "weight": 35,
                "code": "docs = ['hoc may rat thu vi', 'hoc sau va hoc may', 'du lieu khoa hoc']; mat, vocab = compute_tfidf(docs); assert mat.shape == (3, len(vocab)); assert np.allclose(np.linalg.norm(mat, axis=1), 1.0)",
            },
            {
                "name": "Từ đặc trưng của văn bản có trọng số cao hơn từ xuất hiện ở mọi nơi",
                "is_hidden": False,
                "weight": 35,
                "code": "docs = ['ml python', 'ml java']; mat, vocab = compute_tfidf(docs); idx_ml = vocab.index('ml'); idx_py = vocab.index('python'); assert mat[0, idx_py] > mat[0, idx_ml]",
            },
            {
                "name": "Xử lý văn bản rỗng không sinh NaN",
                "is_hidden": True,
                "weight": 30,
                "code": "mat, vocab = compute_tfidf(['ai ml', '']); assert np.isfinite(mat).all() and np.allclose(mat[1], 0.0)",
            },
        ],
    },
    # 21. BLEU Score
    {
        "slug": "bleu-score-nlp",
        "title": "NLP: Đánh giá Dịch máy với Chỉ số BLEU Score",
        "difficulty": "intermediate",
        "category": "NLP",
        "skill_domain": "nlp_cv",
        "course_slug": "nlp-cv-recsys-from-scratch",
        "lesson_slug": "tfidf-and-bleu-nlp",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 85,
        "order_index": 21,
        "description_md": """Cài đặt hàm `bleu_score(reference: list[str], candidate: list[str], max_n: int = 4) -> float` tính BLEU từ 1-gram đến `max_n`-gram với trọng số đều.

### Công thức
- Với mỗi bậc $n \\in \\{1, \\dots, \\text{max\\_n}\\}$, tính clipped n-gram precision $p_n = \\frac{\\sum \\min(\\text{count}_{cand}(g), \\text{count}_{ref}(g))}{\\max(1, |cand| - n + 1)}$.
- Nếu `candidate` rỗng hoặc có bất kỳ $p_n = 0$, trả về `0.0`.
- Brevity Penalty: $\\text{BP} = 1.0$ nếu $|cand| > |ref|$, ngược lại $\\text{BP} = \\exp(1 - |ref| / |cand|)$.
- $\\text{BLEU} = \\text{BP} \\cdot \\exp\\left(\\frac{1}{\\text{max\\_n}} \\sum_{n=1}^{\\text{max\\_n}} \\ln(p_n)\\right)$.""",
        "starter_code": """import math
from collections import Counter

def bleu_score(reference: list[str], candidate: list[str], max_n: int = 4) -> float:
    # Viết cài đặt BLEU score ở đây
    pass
""",
        "solution_code": """import math
from collections import Counter

def bleu_score(reference: list[str], candidate: list[str], max_n: int = 4) -> float:
    c_len = len(candidate)
    r_len = len(reference)
    if c_len == 0:
        return 0.0

    precisions = []
    for n in range(1, max_n + 1):
        if c_len < n:
            return 0.0
        cand_ngrams = Counter(tuple(candidate[i:i + n]) for i in range(c_len - n + 1))
        ref_ngrams = Counter(tuple(reference[i:i + n]) for i in range(max(0, r_len - n + 1)))
        clipped = sum(min(cnt, ref_ngrams[ng]) for ng, cnt in cand_ngrams.items())
        total = c_len - n + 1
        if clipped == 0:
            return 0.0
        precisions.append(clipped / total)

    bp = 1.0 if c_len > r_len else math.exp(1.0 - (r_len / c_len))
    log_avg = sum(math.log(p) for p in precisions) / max_n
    return float(bp * math.exp(log_avg))
""",
        "hints": [
            "Sử dụng `collections.Counter` trên các tuple n-gram `tuple(tokens[i:i+n])`.",
        ],
        "test_cases": [
            {
                "name": "Câu khớp hoàn toàn đạt BLEU = 1.0",
                "is_hidden": False,
                "weight": 35,
                "code": "ref = ['the', 'cat', 'sat', 'on', 'the', 'mat']; assert np.isclose(bleu_score(ref, ref, 4), 1.0)",
            },
            {
                "name": "Kiểm thử lặp từ bị clipped và Brevity Penalty",
                "is_hidden": False,
                "weight": 35,
                "code": "ref = ['the', 'cat', 'is', 'on', 'the', 'mat']; cand = ['the', 'the', 'the']; assert np.isclose(bleu_score(ref, cand, 1), (2/3) * np.exp(1 - 6/3), atol=1e-6)",
            },
            {
                "name": "Câu rỗng hoặc không trùng n-gram trả về 0.0",
                "is_hidden": True,
                "weight": 30,
                "code": "assert bleu_score(['a', 'b', 'c', 'd'], [], 4) == 0.0; assert bleu_score(['a', 'b', 'c', 'd'], ['x', 'y', 'z', 'w'], 4) == 0.0",
            },
        ],
    },
    # 22. IoU Bounding Box
    {
        "slug": "iou-bounding-box-cv",
        "title": "Thị giác Máy tính: Tính IoU & Ma trận IoU Bounding Box",
        "difficulty": "beginner",
        "category": "Thị giác Máy tính",
        "skill_domain": "nlp_cv",
        "course_slug": "nlp-cv-recsys-from-scratch",
        "lesson_slug": "cv-iou-and-patch-vision",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 55,
        "order_index": 22,
        "description_md": """Viết hai hàm tính **Intersection over Union (IoU)** cho tọa độ khung `[x1, y1, x2, y2]`:
1. `compute_iou(box1, box2) -> float`: trả về IoU của 2 khung (trả về `0.0` nếu không giao nhau hoặc hợp bằng 0).
2. `compute_iou_matrix(boxes1, boxes2) -> np.ndarray`: nhận `boxes1` shape `(M, 4)` và `boxes2` shape `(N, 4)`, trả về ma trận `(M, N)` chứa IoU từng cặp.""",
        "starter_code": """import numpy as np

def compute_iou(box1, box2) -> float:
    pass

def compute_iou_matrix(boxes1: np.ndarray, boxes2: np.ndarray) -> np.ndarray:
    pass
""",
        "solution_code": """import numpy as np

def compute_iou(box1, box2) -> float:
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area1 = max(0.0, box1[2] - box1[0]) * max(0.0, box1[3] - box1[1])
    area2 = max(0.0, box2[2] - box2[0]) * max(0.0, box2[3] - box2[1])
    union = area1 + area2 - inter
    return float(inter / union) if union > 0 else 0.0

def compute_iou_matrix(boxes1: np.ndarray, boxes2: np.ndarray) -> np.ndarray:
    b1 = np.asarray(boxes1, dtype=np.float64)[:, None, :]
    b2 = np.asarray(boxes2, dtype=np.float64)[None, :, :]
    x1 = np.maximum(b1[..., 0], b2[..., 0])
    y1 = np.maximum(b1[..., 1], b2[..., 1])
    x2 = np.minimum(b1[..., 2], b2[..., 2])
    y2 = np.minimum(b1[..., 3], b2[..., 3])
    inter = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    area1 = np.maximum(0.0, b1[..., 2] - b1[..., 0]) * np.maximum(0.0, b1[..., 3] - b1[..., 1])
    area2 = np.maximum(0.0, b2[..., 2] - b2[..., 0]) * np.maximum(0.0, b2[..., 3] - b2[..., 1])
    union = area1 + area2 - inter
    return np.where(union > 0, inter / np.maximum(union, 1e-12), 0.0)
""",
        "hints": [
            "Chiều rộng giao là `max(0, min(x2_1, x2_2) - max(x1_1, x1_2))`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm thử cặp trùng khớp, giao một phần và rời nhau",
                "is_hidden": False,
                "weight": 35,
                "code": "assert np.isclose(compute_iou([0,0,10,10], [0,0,10,10]), 1.0); assert compute_iou([0,0,5,5], [6,6,10,10]) == 0.0; assert np.isclose(compute_iou([0,0,2,2], [1,1,3,3]), 1.0/7.0)",
            },
            {
                "name": "Kiểm thử ma trận IoU (M, N)",
                "is_hidden": False,
                "weight": 35,
                "code": "b1 = np.array([[0,0,10,10], [20,20,30,30]]); b2 = np.array([[0,0,10,10], [5,5,15,15], [20,20,30,30]]); mat = compute_iou_matrix(b1, b2); assert mat.shape == (2, 3) and np.isclose(mat[0, 0], 1.0) and np.isclose(mat[1, 2], 1.0) and mat[1, 0] == 0.0",
            },
            {
                "name": "Khung diện tích 0 không gây chia 0",
                "is_hidden": True,
                "weight": 30,
                "code": "assert compute_iou([1,1,1,1], [1,1,1,1]) == 0.0",
            },
        ],
    },
    # 23. Item-CF Adjusted Cosine Similarity
    {
        "slug": "item-cf-adjusted-cosine",
        "title": "Hệ Gợi ý: Adjusted Cosine Similarity (Lọc cộng tác)",
        "difficulty": "intermediate",
        "category": "Hệ Gợi ý",
        "skill_domain": "nlp_cv",
        "course_slug": "nlp-cv-recsys-from-scratch",
        "lesson_slug": "collaborative-filtering-recsys",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 80,
        "order_index": 23,
        "description_md": """Cài đặt hàm `adjusted_cosine_similarity(ratings, item_i, item_j)` cho ma trận đánh giá `ratings` shape `(U, I)` (giá trị `0` hoặc `np.nan` biểu thị chưa đánh giá).

### Quy tắc tính
1. Với mỗi người dùng $u$, tính điểm trung bình $\\bar{R}_u$ chỉ trên những sản phẩm mà người dùng $u$ **đã đánh giá** ($> 0$ và không phải `NaN`).
2. Tìm tập người dùng $U_{ij}$ đã đánh giá **cả hai** sản phẩm `item_i` và `item_j`.
3. Tính Cosine trên phần dư $(R_{u,i} - \\bar{R}_u)$ và $(R_{u,j} - \\bar{R}_u)$. Nếu $U_{ij}$ rỗng hoặc mẫu số bằng 0, trả về `0.0`.""",
        "starter_code": """import numpy as np

def adjusted_cosine_similarity(ratings: np.ndarray, item_i: int, item_j: int) -> float:
    ratings = np.asarray(ratings, dtype=np.float64)
    # Viết cài đặt Adjusted Cosine Similarity ở đây
    pass
""",
        "solution_code": """import numpy as np

def adjusted_cosine_similarity(ratings: np.ndarray, item_i: int, item_j: int) -> float:
    R = np.asarray(ratings, dtype=np.float64)
    valid = (~np.isnan(R)) & (R > 0)
    co_users = np.where(valid[:, item_i] & valid[:, item_j])[0]
    if len(co_users) == 0:
        return 0.0

    diffs_i = []
    diffs_j = []
    for u in co_users:
        user_mean = float(np.mean(R[u, valid[u]]))
        diffs_i.append(R[u, item_i] - user_mean)
        diffs_j.append(R[u, item_j] - user_mean)

    di = np.asarray(diffs_i, dtype=np.float64)
    dj = np.asarray(diffs_j, dtype=np.float64)
    denom = float(np.linalg.norm(di) * np.linalg.norm(dj))
    return float(np.dot(di, dj) / denom) if denom > 0 else 0.0
""",
        "hints": [
            "Nhớ tính `user_mean` trên TẤT CẢ các item mà user `u` đã đánh giá (không chỉ riêng item_i và item_j).",
        ],
        "test_cases": [
            {
                "name": "Hai sản phẩm tương đồng thuận đạt giá trị dương cao",
                "is_hidden": False,
                "weight": 35,
                "code": "R = np.array([[5, 5, 1], [4, 4, 2], [2, 2, 5]], dtype=float); assert adjusted_cosine_similarity(R, 0, 1) > 0.99; assert adjusted_cosine_similarity(R, 0, 2) < -0.9",
            },
            {
                "name": "Xử lý giá trị 0 / NaN chưa đánh giá",
                "is_hidden": False,
                "weight": 35,
                "code": "R = np.array([[5, 0, 1], [0, 4, 2], [4, 5, 1], [2, 1, 5]], dtype=float); s = adjusted_cosine_similarity(R, 0, 1); assert -1.0 <= s <= 1.0 and s > 0.5",
            },
            {
                "name": "Không có người dùng chung trả về 0.0",
                "is_hidden": True,
                "weight": 30,
                "code": "R = np.array([[5, 0], [0, 4]], dtype=float); assert adjusted_cosine_similarity(R, 0, 1) == 0.0",
            },
        ],
    },
    # 24. Paper Track: Transformer Positional Encoding & LayerNorm
    {
        "slug": "transformers-layer-norm-pe",
        "title": "Paper Transformer: Positional Encoding & Layer Normalization",
        "difficulty": "intermediate",
        "category": "Paper: Transformer",
        "skill_domain": "deep_learning",
        "course_slug": "neural-networks-and-transformers",
        "lesson_slug": "transformer-architecture-overview",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra"],
        "xp_reward": 95,
        "order_index": 24,
        "description_md": """Cài đặt hai khối kiến trúc còn lại của bài báo *Attention Is All You Need*:
1. `sinusoidal_positional_encoding(seq_len, d_model)`:
   $$PE_{(pos, 2i)} = \\sin\\left(\\frac{pos}{10000^{2i / d_{\\text{model}}}}\\right), \\quad PE_{(pos, 2i+1)} = \\cos\\left(\\frac{pos}{10000^{2i / d_{\\text{model}}}}\\right)$$
2. `layer_norm(x, gamma, beta, eps=1e-5)`: chuẩn hóa theo trục cuối cùng (`axis=-1`):
   $$\\hat{x} = \\frac{x - \\mu}{\\sqrt{\\sigma^2 + \\epsilon}} \\cdot \\gamma + \\beta$$""",
        "starter_code": """import numpy as np

def sinusoidal_positional_encoding(seq_len: int, d_model: int) -> np.ndarray:
    pass

def layer_norm(x: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    pass
""",
        "solution_code": """import numpy as np

def sinusoidal_positional_encoding(seq_len: int, d_model: int) -> np.ndarray:
    pos = np.arange(seq_len)[:, None]
    div_term = np.exp(np.arange(0, d_model, 2) * (-np.log(10000.0) / d_model))
    pe = np.zeros((seq_len, d_model), dtype=np.float64)
    pe[:, 0::2] = np.sin(pos * div_term)
    pe[:, 1::2] = np.cos(pos * div_term[:pe[:, 1::2].shape[1]])
    return pe

def layer_norm(x: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    gamma = np.asarray(gamma, dtype=np.float64)
    beta = np.asarray(beta, dtype=np.float64)
    mean = np.mean(x, axis=-1, keepdims=True)
    var = np.var(x, axis=-1, keepdims=True)
    return ((x - mean) / np.sqrt(var + eps)) * gamma + beta
""",
        "hints": [
            "Dùng slicing `pe[:, 0::2]` và `pe[:, 1::2]` để điền sin/cos cho các chiều chẵn/lẻ.",
            "Trong `layer_norm`, tính `mean` và `var` với `axis=-1, keepdims=True`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm tra shape và giá trị tại pos=0 của Positional Encoding",
                "is_hidden": False,
                "weight": 35,
                "code": "pe = sinusoidal_positional_encoding(10, 8); assert pe.shape == (10, 8); assert np.allclose(pe[0, 0::2], 0.0) and np.allclose(pe[0, 1::2], 1.0)",
            },
            {
                "name": "Kiểm tra LayerNorm trên tensor 3D (B, T, D)",
                "is_hidden": False,
                "weight": 35,
                "code": "rng = np.random.default_rng(2); x = rng.normal(5, 3, size=(2, 4, 6)); y = layer_norm(x, np.ones(6), np.zeros(6)); assert np.allclose(y.mean(axis=-1), 0.0, atol=1e-6) and np.allclose(y.var(axis=-1), 1.0, atol=1e-4)",
            },
            {
                "name": "Kiểm tra gamma & beta trong LayerNorm",
                "is_hidden": True,
                "weight": 30,
                "code": "x = np.array([[1.0, 2.0, 3.0]]); y = layer_norm(x, np.array([2., 2., 2.]), np.array([1., 1., 1.])); assert np.allclose(y.mean(axis=-1), 1.0, atol=1e-5)",
            },
        ],
    },
    # 25. Paper Track: DDPM Forward Diffusion
    {
        "slug": "ddpm-forward-diffusion",
        "title": "Paper DDPM: Lịch nhiễu Tuyến tính & Quá trình Khuếch tán Thuận",
        "difficulty": "advanced",
        "category": "Paper: DDPM",
        "skill_domain": "deep_learning",
        "course_slug": "neural-networks-and-transformers",
        "lesson_slug": "transformer-architecture-overview",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra", "deep_learning"],
        "xp_reward": 110,
        "order_index": 25,
        "description_md": """Cài đặt quá trình khuếch tán thuận (Forward Diffusion) trong bài báo *Denoising Diffusion Probabilistic Models (Ho et al., 2020)*.

### Công thức
1. `linear_beta_schedule(T, beta_start=1e-4, beta_end=0.02)`:
   - Tạo `betas = np.linspace(beta_start, beta_end, T)`
   - `alphas = 1.0 - betas`
   - `alphas_cumprod = np.cumprod(alphas)` ($\\bar{\\alpha}_t$)
   - Trả về `(betas, alphas, alphas_cumprod)`.
2. `ddpm_forward_sample(x0, t, alphas_cumprod, noise)`:
   - $x_t = \\sqrt{\\bar{\\alpha}_t} \\cdot x_0 + \\sqrt{1 - \\bar{\\alpha}_t} \\cdot \\epsilon$ (với `t` có thể là số nguyên hoặc mảng chỉ số batch `(B,)`).""",
        "starter_code": """import numpy as np

def linear_beta_schedule(T: int, beta_start: float = 1e-4, beta_end: float = 0.02):
    pass

def ddpm_forward_sample(x0: np.ndarray, t, alphas_cumprod: np.ndarray, noise: np.ndarray) -> np.ndarray:
    pass
""",
        "solution_code": """import numpy as np

def linear_beta_schedule(T: int, beta_start: float = 1e-4, beta_end: float = 0.02):
    betas = np.linspace(beta_start, beta_end, T, dtype=np.float64)
    alphas = 1.0 - betas
    alphas_cumprod = np.cumprod(alphas)
    return betas, alphas, alphas_cumprod

def ddpm_forward_sample(x0: np.ndarray, t, alphas_cumprod: np.ndarray, noise: np.ndarray) -> np.ndarray:
    x0 = np.asarray(x0, dtype=np.float64)
    noise = np.asarray(noise, dtype=np.float64)
    a_bar = np.asarray(alphas_cumprod, dtype=np.float64)[t]
    while np.ndim(a_bar) < x0.ndim:
        a_bar = np.expand_dims(a_bar, axis=-1)
    return np.sqrt(a_bar) * x0 + np.sqrt(1.0 - a_bar) * noise
""",
        "hints": [
            "Dùng `while np.ndim(a_bar) < x0.ndim: a_bar = np.expand_dims(a_bar, axis=-1)` để broadcast mượt cho cả `t` scalar và mảng batch `(B,)`.",
        ],
        "test_cases": [
            {
                "name": "Kiểm tra lịch beta giảm dần alpha_bar theo thời gian",
                "is_hidden": False,
                "weight": 35,
                "code": "b, a, abar = linear_beta_schedule(1000); assert len(b) == 1000 and abar[0] > 0.99 and abar[-1] < 0.01",
            },
            {
                "name": "Kiểm thử công thức x_t với t nguyên và t batch",
                "is_hidden": False,
                "weight": 35,
                "code": "_, _, abar = linear_beta_schedule(100); x0 = np.ones((2, 3, 4)); eps = np.zeros_like(x0); xt = ddpm_forward_sample(x0, np.array([0, 99]), abar, eps); assert np.allclose(xt[0], np.sqrt(abar[0])) and np.allclose(xt[1], np.sqrt(abar[99]))",
            },
            {
                "name": "Bảo toàn phương sai đơn vị ở bước nhiễu cuối",
                "is_hidden": True,
                "weight": 30,
                "code": "_, _, abar = linear_beta_schedule(1000); rng = np.random.default_rng(0); x0 = rng.normal(size=(500, 4)); eps = rng.normal(size=(500, 4)); xt = ddpm_forward_sample(x0, 999, abar, eps); assert np.allclose(xt.std(), 1.0, atol=0.1)",
            },
        ],
    },
    # 26. Paper Track: Vision Transformer Patch Embedding
    {
        "slug": "vit-patch-embedding",
        "title": "Paper ViT: Vision Transformer Patch Embedding & CLS Token",
        "difficulty": "advanced",
        "category": "Paper: ViT",
        "skill_domain": "deep_learning",
        "course_slug": "nlp-cv-recsys-from-scratch",
        "lesson_slug": "cv-iou-and-patch-vision",
        "dataset_slug": None,
        "prerequisites": ["linear_algebra", "deep_learning"],
        "xp_reward": 115,
        "order_index": 26,
        "description_md": """Cài đặt tầng **Patch Embedding** trong bài báo *An Image is Worth 16x16 Words (Vision Transformer)*.

### Yêu cầu
Viết hàm `vit_patch_embed(images, patch_size, W_proj, b_proj, cls_token)`:
- `images`: tensor ảnh batch shape `(B, H, W, C)` (giả sử `H` và `W` chia hết cho `patch_size` $P$).
- Chia mỗi ảnh thành $N = (H/P) \\times (W/P)$ mảnh không chồng lấn theo thứ tự hàng-trước (row-major), trải phẳng mỗi mảnh thành vector độ dài $P \\cdot P \\cdot C$.
- Chiếu tuyến tính: `tokens = patches @ W_proj + b_proj` với `W_proj` shape `(P*P*C, D)` và `b_proj` shape `(D,)`.
- Ghép `cls_token` (shape `(1, 1, D)` hoặc `(D,)`) vào đầu chuỗi của mỗi ảnh trong batch.
- **Trả về:** tensor shape `(B, N + 1, D)`.""",
        "starter_code": """import numpy as np

def vit_patch_embed(images: np.ndarray, patch_size: int, W_proj: np.ndarray, b_proj: np.ndarray, cls_token: np.ndarray) -> np.ndarray:
    images = np.asarray(images, dtype=np.float64)
    # Viết cài đặt ViT Patch Embedding ở đây
    pass
""",
        "solution_code": """import numpy as np

def vit_patch_embed(images: np.ndarray, patch_size: int, W_proj: np.ndarray, b_proj: np.ndarray, cls_token: np.ndarray) -> np.ndarray:
    images = np.asarray(images, dtype=np.float64)
    B, H, W, C = images.shape
    P = patch_size
    nh, nw = H // P, W // P
    # (B, nh, P, nw, P, C) -> (B, nh, nw, P, P, C) -> (B, nh*nw, P*P*C)
    patches = images.reshape(B, nh, P, nw, P, C).transpose(0, 1, 3, 2, 4, 5).reshape(B, nh * nw, P * P * C)
    tokens = patches @ np.asarray(W_proj, dtype=np.float64) + np.asarray(b_proj, dtype=np.float64)
    cls = np.asarray(cls_token, dtype=np.float64).reshape(1, 1, -1)
    cls_batch = np.broadcast_to(cls, (B, 1, tokens.shape[-1]))
    return np.concatenate([cls_batch, tokens], axis=1)
""",
        "hints": [
            "Dùng `images.reshape(B, H//P, P, W//P, P, C).transpose(0, 1, 3, 2, 4, 5)` để giữ đúng thứ tự không gian của từng patch.",
        ],
        "test_cases": [
            {
                "name": "Kiểm tra shape đầu ra (B, N+1, D)",
                "is_hidden": False,
                "weight": 35,
                "code": "imgs = np.ones((2, 8, 8, 3)); W = np.eye(12, 16); b = np.zeros(16); cls = np.ones((1, 1, 16)); out = vit_patch_embed(imgs, 2, W, b, cls); assert out.shape == (2, 17, 16)",
            },
            {
                "name": "Kiểm tra đúng giá trị từng patch và vị trí CLS token",
                "is_hidden": False,
                "weight": 35,
                "code": "img = np.arange(16.0).reshape(1, 4, 4, 1); W = np.eye(4); b = np.zeros(4); cls = np.full((4,), 99.0); out = vit_patch_embed(img, 2, W, b, cls); assert np.allclose(out[0, 0], 99.0); assert np.allclose(out[0, 1], [0, 1, 4, 5]); assert np.allclose(out[0, 2], [2, 3, 6, 7])",
            },
            {
                "name": "Kiểm tra bias b_proj và nhiều ảnh trong batch",
                "is_hidden": True,
                "weight": 30,
                "code": "imgs = np.zeros((3, 6, 6, 1)); W = np.zeros((9, 4)); b = np.array([1., 2., 3., 4.]); cls = np.zeros((1, 1, 4)); out = vit_patch_embed(imgs, 3, W, b, cls); assert out.shape == (3, 5, 4) and np.allclose(out[:, 1:, :], b)",
            },
        ],
    },
]
