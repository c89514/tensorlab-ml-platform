export interface GlossaryEntry {
  termEn: string;
  termVi: string;
  definition: string;
}

export interface QuickCheckQuestion {
  question: string;
  options: {
    text: string;
    isCorrect: boolean;
    feedback: string;
  }[];
}

export interface LessonEnrichment {
  quickCheck: QuickCheckQuestion;
  glossary: string[];
}

export const ML_GLOSSARY: Record<string, GlossaryEntry> = {
  feature: {
    termEn: 'Feature',
    termVi: 'Đặc trưng',
    definition: 'Biến đầu vào mà mô hình sử dụng để đưa ra dự đoán (ví dụ: diện tích, số phòng ngủ của ngôi nhà).',
  },
  label: {
    termEn: 'Label',
    termVi: 'Nhãn / Đáp án',
    definition: 'Giá trị mục tiêu thực tế mà mô hình Học có giám sát cần học để dự đoán (ví dụ: giá nhà thật).',
  },
  loss: {
    termEn: 'Loss Function',
    termVi: 'Hàm mất mát',
    definition: 'Con số đo mức độ sai lệch giữa dự đoán của mô hình và nhãn thật trên tập huấn luyện; giá trị càng nhỏ càng tốt.',
  },
  broadcasting: {
    termEn: 'Broadcasting',
    termVi: 'Mở rộng kích thước tự động',
    definition: 'Cơ chế của NumPy tự động co giãn mảng có chiều kích thước 1 để cộng/trừ/nhân trực tiếp với mảng lớn mà không cần vòng lặp.',
  },
  dot_product: {
    termEn: 'Dot Product',
    termVi: 'Tích vô hướng',
    definition: 'Phép nhân từng phần tử tương ứng giữa hai vector rồi cộng tổng lại, nền tảng của tầng tuyến tính và Attention.',
  },
  gradient_descent: {
    termEn: 'Gradient Descent',
    termVi: 'Hạ độ dốc',
    definition: 'Thuật toán tối ưu lặp đi lặp lại việc điều chỉnh tham số ngược hướng đạo hàm để tìm cực tiểu hàm mất mát.',
  },
  learning_rate: {
    termEn: 'Learning Rate (η)',
    termVi: 'Tốc độ học',
    definition: 'Siêu tham số quyết định độ lớn mỗi bước cập nhật; quá nhỏ khiến học chậm, quá lớn dễ gây phân kỳ.',
  },
  logits: {
    termEn: 'Logits',
    termVi: 'Điểm thô trước Softmax',
    definition: 'Vector giá trị thực chưa chuẩn hóa đi ra từ tầng cuối của mô hình phân loại trước khi biến thành xác suất.',
  },
  softmax: {
    termEn: 'Softmax',
    termVi: 'Hàm Softmax',
    definition: 'Hàm chuyển vector logits bất kỳ thành phân phối xác suất không âm có tổng đúng bằng 1.0.',
  },
  mse: {
    termEn: 'Mean Squared Error (MSE)',
    termVi: 'Sai số bình phương trung bình',
    definition: 'Trung bình cộng bình phương hiệu giữa giá trị dự đoán và nhãn thật, phạt nặng các dự đoán lệch lớn.',
  },
  normal_equation: {
    termEn: 'Normal Equation',
    termVi: 'Phương trình chuẩn / Nghiệm đóng',
    definition: 'Công thức giải tích tìm nghiệm tối ưu của Hồi quy Tuyến tính chỉ bằng một phép tính ma trận mà không cần lặp.',
  },
  overfitting: {
    termEn: 'Overfitting',
    termVi: 'Quá khớp / Học tủ',
    definition: 'Hiện tượng mô hình khớp quá sát cả nhiễu trên tập Train khiến sai số trên dữ liệu mới (Test) tăng cao.',
  },
  regularization: {
    termEn: 'Regularization (L1 / L2)',
    termVi: 'Điều chuẩn phạt trọng số',
    definition: 'Kỹ thuật cộng thêm thành phần phạt độ lớn trọng số vào hàm Loss để mô hình đơn giản và tổng quát hơn.',
  },
  sigmoid: {
    termEn: 'Sigmoid Function',
    termVi: 'Hàm Sigmoid',
    definition: 'Hàm hình chữ S ánh xạ mọi số thực vào khoảng xác suất (0, 1) dùng trong phân loại nhị phân.',
  },
  cross_entropy: {
    termEn: 'Cross-Entropy Loss',
    termVi: 'Hàm mất mát Entropy chéo',
    definition: 'Hàm đo độ lệch giữa phân phối xác suất dự đoán và nhãn thực tế, phạt rất nặng khi dự đoán tự tin sai.',
  },
  data_leakage: {
    termEn: 'Data Leakage',
    termVi: 'Rò rỉ dữ liệu',
    definition: 'Lỗi đưa thông tin thống kê của tập Test (như mean/std hoặc nhãn) lọt vào bước huấn luyện khiến điểm kiểm thử bị ảo.',
  },
  f1_score: {
    termEn: 'Precision, Recall & F1',
    termVi: 'Độ chuẩn, Độ phủ & F1-Score',
    definition: 'Precision đo tỷ lệ báo đúng trong số dự đoán dương; Recall đo tỷ lệ bắt trúng dương tính thật; F1 là trung bình điều hòa của cả hai.',
  },
  unsupervised: {
    termEn: 'Unsupervised Learning',
    termVi: 'Học không giám sát',
    definition: 'Nhánh Học máy tự tìm cấu trúc ẩn, cụm hoặc chiều dữ liệu chính từ đầu vào X mà không cần nhãn đáp án y.',
  },
  clustering: {
    termEn: 'K-Means Clustering',
    termVi: 'Phân cụm K-Means',
    definition: 'Thuật toán chia dữ liệu vào K nhóm dựa trên khoảng cách Euclidean tới K tâm cụm được cập nhật luân phiên.',
  },
  pca: {
    termEn: 'PCA',
    termVi: 'Phân tích thành phần chính',
    definition: 'Kỹ thuật giảm chiều dữ liệu tuyến tính bằng cách chiếu dữ liệu lên các trục trực giao giữ nhiều phương sai nhất.',
  },
  silhouette: {
    termEn: 'Silhouette Score',
    termVi: 'Chỉ số Silhouette',
    definition: 'Thước đo chất lượng phân cụm trong [-1, 1] so sánh độ gắn kết nội cụm với khoảng cách tới cụm gần nhất.',
  },
  relu: {
    termEn: 'ReLU Activation',
    termVi: 'Hàm kích hoạt ReLU',
    definition: 'Hàm phi tuyến max(0, x) giúp mạng nơ-ron học quan hệ phức tạp và hạn chế hiện tượng triệt tiêu gradient.',
  },
  backprop: {
    termEn: 'Backpropagation',
    termVi: 'Lan truyền ngược',
    definition: 'Thuật toán áp dụng quy tắc dây chuyền (Chain Rule) để truyền đạo hàm hàm Loss từ đầu ra về cập nhật từng lớp trọng số.',
  },
  attention: {
    termEn: 'Self-Attention (Q, K, V)',
    termVi: 'Cơ chế Tự chú ý',
    definition: 'Cơ chế cho phép mỗi token trong chuỗi tính mức độ liên quan với mọi token khác thông qua bộ ba Query, Key, Value.',
  },
  causal_mask: {
    termEn: 'Causal Masking',
    termVi: 'Mặt nạ nhân quả',
    definition: 'Ma trận tam giác che các vị trí tương lai bằng -∞ trước Softmax để mô hình sinh ngôn ngữ không nhìn trộm từ sau.',
  },
  residual: {
    termEn: 'Residual Connection',
    termVi: 'Kết nối tắt (Skip Connection)',
    definition: 'Cộng trực tiếp đầu vào x vào đầu ra khối mạng y = x + F(x) giúp huấn luyện mạng rất sâu mà không mất gradient.',
  },
  cnn: {
    termEn: 'CNN & Convolution',
    termVi: 'Mạng tích chập',
    definition: 'Kiến trúc dùng các bộ lọc (kernel) chia sẻ trọng số trượt trên ảnh để trích xuất đặc trưng không gian theo tầng.',
  },
  iou: {
    termEn: 'IoU (Intersection over Union)',
    termVi: 'Tỷ lệ giao trên hợp',
    definition: 'Thước đo độ khớp giữa khung dự đoán và khung nhãn thật trong bài toán phát hiện vật thể, nằm trong [0, 1].',
  },
  tfidf: {
    termEn: 'TF-IDF',
    termVi: 'Tần suất từ - Nghịch đảo văn bản',
    definition: 'Phương pháp biểu diễn văn bản đề cao từ xuất hiện nhiều trong tài liệu hiện tại nhưng hiếm gặp ở tài liệu khác.',
  },
  collaborative_filtering: {
    termEn: 'Collaborative Filtering',
    termVi: 'Lọc cộng tác',
    definition: 'Kỹ thuật hệ gợi ý dự đoán sở thích của người dùng dựa trên sự tương đồng hành vi đánh giá giữa các người dùng/sản phẩm.',
  },
  feature_scaling: {
    termEn: 'Z-Score / Min-Max Scaling',
    termVi: 'Chuẩn hóa thang đo đặc trưng',
    definition: 'Biến đổi các cột số về cùng phạm vi (trung bình 0, độ lệch chuẩn 1 hoặc [0, 1]) để thuật toán tối ưu hội tụ công bằng.',
  },
  one_hot: {
    termEn: 'One-Hot Encoding',
    termVi: 'Mã hóa Một nóng',
    definition: 'Chuyển nhãn phân loại thành vector nhị phân chỉ có một phần tử bằng 1 tại vị trí danh mục đó, tránh tạo thứ tự giả.',
  },
  embedding: {
    termEn: 'Embedding',
    termVi: 'Vector nhúng dày đặc',
    definition: 'Biểu diễn các đối tượng rời rạc (từ vựng, ID sản phẩm) thành vector số thực ít chiều lưu giữ quan hệ ngữ nghĩa.',
  },
  ema: {
    termEn: 'EMA & Lag Features',
    termVi: 'Trung bình trượt hàm mũ & Độ trễ',
    definition: 'EMA gán trọng số cao cho quan sát mới nhất trong chuỗi thời gian; Lag chuyển giá trị quá khứ thành cột đặc trưng.',
  },
  data_drift: {
    termEn: 'Data Drift (PSI)',
    termVi: 'Trôi dữ liệu thực tế',
    definition: 'Sự dịch chuyển phân phối dữ liệu đầu vào khi vận hành thực tế so với tập huấn luyện, đo bằng chỉ số PSI.',
  },
  fairness: {
    termEn: 'ML Fairness & Proxy Bias',
    termVi: 'Công bằng AI & Biến đại diện',
    definition: 'Đảm bảo mô hình không đối xử thiên lệch giữa các nhóm dân cư, ngay cả khi đã xóa cột nhạy cảm nhưng vẫn còn biến proxy.',
  },
};

export const LESSON_ENRICHMENTS: Record<string, LessonEnrichment> = {
  'ml-zero-to-hero-roadmap': {
    quickCheck: {
      question: 'Mục tiêu của thuật toán tối ưu (Optimizer) trong vòng lặp Học máy là gì?',
      options: [
        {
          text: 'Điều chỉnh bộ tham số θ để hàm mất mát giảm xuống mức nhỏ nhất',
          isCorrect: true,
          feedback: 'Chính xác! Mô hình học bằng cách cập nhật dần tham số θ nhằm cực tiểu hóa sai số đo bởi hàm mất mát.',
        },
        {
          text: 'Xóa bớt dữ liệu huấn luyện để chạy nhanh hơn',
          isCorrect: false,
          feedback: 'Chưa đúng. Optimizer cập nhật tham số mô hình chứ không tự ý xóa dữ liệu.',
        },
        {
          text: 'Biến đổi nhãn thực tế y cho khớp với dự đoán ban đầu',
          isCorrect: false,
          feedback: 'Chưa đúng. Nhãn y là đáp án chuẩn cố định; mô hình phải chỉnh tham số θ để dự đoán khớp với y.',
        },
      ],
    },
    glossary: ['feature', 'label', 'loss'],
  },
  'vector-matrix-broadcasting': {
    quickCheck: {
      question: 'Nếu ma trận X có shape (3, 2) và vector mean có shape (1, 2), phép trừ X - mean hoạt động như thế nào trong NumPy?',
      options: [
        {
          text: 'Báo lỗi vì số hàng không bằng nhau',
          isCorrect: false,
          feedback: 'Không báo lỗi đâu! Nhờ cơ chế Broadcasting, kích thước 1 ở trục hàng sẽ tự động mở rộng thành 3.',
        },
        {
          text: 'Tự động lấy từng hàng của X trừ đi cùng vector mean (1, 2)',
          isCorrect: true,
          feedback: 'Chuẩn xác! Đây chính là sức mạnh của Broadcasting kết hợp keepdims=True.',
        },
        {
          text: 'Chỉ trừ hàng đầu tiên của X và giữ nguyên 2 hàng sau',
          isCorrect: false,
          feedback: 'Chưa đúng. Broadcasting áp dụng cho toàn bộ 3 hàng đồng thời.',
        },
      ],
    },
    glossary: ['broadcasting', 'dot_product', 'feature'],
  },
  'gradient-descent-intuition': {
    quickCheck: {
      question: 'Tại điểm θ hiện tại, nếu đạo hàm L\'(θ) mang dấu ÂM (dốc đi xuống sang phải), công thức θ_mới = θ_cũ - η · L\'(θ) sẽ làm θ thay đổi ra sao?',
      options: [
        {
          text: 'θ tăng lên (dịch chuyển sang phải tiến về đáy thung lũng)',
          isCorrect: true,
          feedback: 'Chính xác! Trừ đi một số âm tương đương với phép cộng dương, giúp θ nhích sang phải về phía cực tiểu.',
        },
        {
          text: 'θ giảm xuống (dịch chuyển sang trái leo ngược lên dốc)',
          isCorrect: false,
          feedback: 'Chưa đúng. Hãy để ý dấu trừ trong công thức: trừ cho số âm sẽ cho kết quả tăng thêm.',
        },
        {
          text: 'θ giữ nguyên không đổi',
          isCorrect: false,
          feedback: 'Chỉ khi đạo hàm bằng 0 thì bước cập nhật mới dừng lại.',
        },
      ],
    },
    glossary: ['gradient_descent', 'learning_rate', 'loss'],
  },
  'softmax-and-numerical-stability': {
    quickCheck: {
      question: 'Tổng tất cả các xác suất sau khi đi qua hàm Softmax cho một mẫu đầu vào luôn bằng bao nhiêu?',
      options: [
        {
          text: 'Bằng 0.0',
          isCorrect: false,
          feedback: 'Sai. Các hàm mũ e^(z_i) luôn dương nên tổng không thể bằng 0.',
        },
        {
          text: 'Luôn đúng bằng 1.0 (100%)',
          isCorrect: true,
          feedback: 'Chính xác! Mỗi lớp nhận một giá trị trong (0, 1) và tổng mọi lớp bằng 1.0.',
        },
        {
          text: 'Phụ thuộc vào giá trị lớn nhất của logits',
          isCorrect: false,
          feedback: 'Chưa đúng. Mẫu số chia cho tổng mọi e^(z_j) nên luôn chuẩn hóa tổng về đúng 1.0.',
        },
      ],
    },
    glossary: ['softmax', 'logits'],
  },
  'linear-regression-normal-equation': {
    quickCheck: {
      question: 'Khi thử nghiệm trên mô phỏng y = w·x + b phía trên, việc thêm cột toàn số 1 vào ma trận X nhằm mục đích gì?',
      options: [
        {
          text: 'Để gộp độ lệch bias b vào chung một vector tham số θ và giải bằng một phép nhân ma trận',
          isCorrect: true,
          feedback: 'Chính xác! Nhờ cột 1 đó, 1·b + x·w được viết gọn thành X_b @ θ.',
        },
        {
          text: 'Để ép đường hồi quy luôn đi qua gốc tọa độ (0, 0)',
          isCorrect: false,
          feedback: 'Ngược lại! Không có cột 1 (không có b) thì đường thẳng mới bị ép đi qua gốc (0, 0).',
        },
        {
          text: 'Để xóa các căn nhà có giá bán âm',
          isCorrect: false,
          feedback: 'Không phải. Cột số 1 thuần túy dùng cho đại số ma trận chứa hệ số chặn b.',
        },
      ],
    },
    glossary: ['mse', 'normal_equation', 'label'],
  },
  'overfitting-regularization-ridge': {
    quickCheck: {
      question: 'Một mô hình đạt R² = 0.99 trên tập Train nhưng chỉ đạt R² = 0.52 trên tập Test. Nó đang gặp vấn đề gì?',
      options: [
        {
          text: 'Underfitting (học quá sơ sài)',
          isCorrect: false,
          feedback: 'Underfitting sẽ cho điểm thấp ở cả tập Train lẫn tập Test.',
        },
        {
          text: 'Overfitting (học vẹt nhiễu trên tập Train nên tổng quát hóa kém)',
          isCorrect: true,
          feedback: 'Chuẩn xác! Khoảng cách rất lớn giữa Train và Test là dấu hiệu điển hình của Overfitting.',
        },
        {
          text: 'Dữ liệu Test chắc chắn bị rò rỉ vào tập Train',
          isCorrect: false,
          feedback: 'Nếu dữ liệu bị rò rỉ (leakage) thì điểm trên Test thường cao bất thường chứ không tụt xuống 0.52.',
        },
      ],
    },
    glossary: ['overfitting', 'regularization', 'mse'],
  },
  'logistic-regression-classification': {
    quickCheck: {
      question: 'Giả sử nhãn thật y = 1. Nếu mô hình Logistic dự đoán xác suất p = 0.95 so với p = 0.05, trường hợp nào có Binary Cross-Entropy Loss nhỏ hơn nhiều?',
      options: [
        {
          text: 'p = 0.95 cho Loss rất nhỏ (~0.05), vì dự đoán tự tin đúng vào nhãn 1',
          isCorrect: true,
          feedback: 'Chính xác! -ln(0.95) ≈ 0.051, trong khi -ln(0.05) ≈ 2.996 bị phạt rất nặng.',
        },
        {
          text: 'p = 0.05 cho Loss nhỏ hơn',
          isCorrect: false,
          feedback: 'Sai. Dự đoán 0.05 khi đáp án là 1 là sai tự tin nên hàm -log(p) sẽ phạt cực lớn.',
        },
        {
          text: 'Cả hai cho mức Loss bằng nhau',
          isCorrect: false,
          feedback: 'Chưa đúng. Hàm log giảm đơn điệu trên (0, 1).',
        },
      ],
    },
    glossary: ['sigmoid', 'cross_entropy'],
  },
  'data-pipeline-and-evaluation-metrics': {
    quickCheck: {
      question: 'Trong bài toán chẩn đoán bệnh hiểm nghèo (ưu tiên KHÔNG BỎ SÓT ca bệnh), khi kéo ngưỡng phân loại xuống thấp hơn (ví dụ 0.5 -> 0.25), chỉ số nào thường tăng lên?',
      options: [
        {
          text: 'Recall (độ phủ bắt trúng ca bệnh thật) tăng lên',
          isCorrect: true,
          feedback: 'Chính xác! Hạ ngưỡng giúp bắt được nhiều ca dương tính thật hơn (giảm FN), dù có thể làm tăng nhẹ báo động giả (FP).',
        },
        {
          text: 'Recall luôn giảm về 0',
          isCorrect: false,
          feedback: 'Ngược lại, tăng ngưỡng lên 0.9 mới khiến Recall giảm.',
        },
        {
          text: 'Số mẫu thực tế trong tập dữ liệu tự thay đổi',
          isCorrect: false,
          feedback: 'Nhãn thực tế không đổi; chỉ ranh giới dự đoán thay đổi.',
        },
      ],
    },
    glossary: ['f1_score', 'data_leakage'],
  },
  'kmeans-clustering-intuition': {
    quickCheck: {
      question: 'Vì sao nên chuẩn hóa Z-Score trước khi chạy K-Means trên tập dữ liệu có cột Thu nhập (15-150 triệu) và cột Tuổi (18-70)?',
      options: [
        {
          text: 'Để tránh cột có thang đo lớn chi phối hoàn toàn phép tính khoảng cách Euclidean',
          isCorrect: true,
          feedback: 'Chính xác! Nếu không chuẩn hóa, chênh lệch vài chục triệu sẽ lấn át hoàn toàn chênh lệch vài chục tuổi.',
        },
        {
          text: 'Vì K-Means bắt buộc mọi cột phải bằng 0',
          isCorrect: false,
          feedback: 'Sai. Chuẩn hóa đưa dữ liệu về trung bình 0 và độ lệch chuẩn 1, không phải ép tất cả về 0.',
        },
        {
          text: 'Để K-Means tự động dự đoán thêm nhãn phân loại có giám sát',
          isCorrect: false,
          feedback: 'K-Means vẫn là thuật toán Học không giám sát.',
        },
      ],
    },
    glossary: ['unsupervised', 'clustering', 'feature_scaling'],
  },
  'pca-eigen-decomposition': {
    quickCheck: {
      question: 'Sau khi gọi np.linalg.eigh(cov) trong NumPy, thứ tự các trị riêng (eigenvalues) trả về đang xếp theo chiều nào?',
      options: [
        {
          text: 'Tăng dần (từ nhỏ nhất đến lớn nhất), nên cần đảo ngược thứ tự trước khi chọn k thành phần đầu',
          isCorrect: true,
          feedback: 'Chính xác! Đây là lỗi phổ biến nhất khi code PCA bằng eigh: phải dùng argsort()[::-1] để lấy các trục phương sai lớn nhất.',
        },
        {
          text: 'Luôn giảm dần sẵn nên có thể cắt [:k] ngay lập tức',
          isCorrect: false,
          feedback: 'Cẩn thận! np.linalg.eigh sắp xếp tăng dần; cắt [:k] ngay sẽ lấy nhầm các trục chứa ít thông tin nhất.',
        },
        {
          text: 'Ngẫu nhiên không theo quy luật',
          isCorrect: false,
          feedback: 'Không ngẫu nhiên — numpy.linalg.eigh luôn sắp xếp trị riêng tăng dần.',
        },
      ],
    },
    glossary: ['pca', 'unsupervised'],
  },
  'evaluating-unsupervised-models': {
    quickCheck: {
      question: 'Nếu tăng số cụm K bằng đúng số điểm dữ liệu N (mỗi điểm là một cụm riêng), sai số Inertia (WCSS) bằng bao nhiêu và có nên chọn K này không?',
      options: [
        {
          text: 'Inertia = 0 nhưng hoàn toàn vô nghĩa vì không gom nhóm được gì cả',
          isCorrect: true,
          feedback: 'Chính xác! Vì vậy ta cần Elbow Method hoặc Silhouette Score để tìm điểm K cân bằng.',
        },
        {
          text: 'Inertia = +∞ nên mô hình luôn chọn K = N',
          isCorrect: false,
          feedback: 'Khi mỗi điểm trùng tâm cụm của chính nó thì khoảng cách bằng 0 nên Inertia = 0.',
        },
        {
          text: 'Đó là cách phân cụm tối ưu nhất ngoài thực tế',
          isCorrect: false,
          feedback: 'Sai. Mục tiêu phân cụm là tìm ít nhóm đại diện có cấu trúc chung.',
        },
      ],
    },
    glossary: ['silhouette', 'clustering', 'broadcasting'],
  },
  'activation-relu-and-backprop': {
    quickCheck: {
      question: 'Điều gì xảy ra nếu xây dựng mạng nơ-ron sâu 10 tầng chỉ toàn phép nhân ma trận tuyến tính mà KHÔNG có hàm kích hoạt (ReLU/Sigmoid)?',
      options: [
        {
          text: 'Toàn bộ 10 tầng gộp lại vẫn suy biến tương đương chỉ 1 phép chiếu tuyến tính duy nhất',
          isCorrect: true,
          feedback: 'Chính xác! Tích các ma trận tuyến tính vẫn là một ma trận tuyến tính nên không học được ranh giới cong.',
        },
        {
          text: 'Mạng vẫn học được mọi hàm phi tuyến phức tạp hơn cả Transformer',
          isCorrect: false,
          feedback: 'Không đúng. Tính phi tuyến của ReLU/Sigmoid/GELU là điều kiện bắt buộc.',
        },
        {
          text: 'Số tham số giảm về 0',
          isCorrect: false,
          feedback: 'Số tham số không về 0, nhưng sức biểu diễn chỉ tương đương hồi quy tuyến tính.',
        },
      ],
    },
    glossary: ['relu', 'backprop', 'cross_entropy'],
  },
  'scaled-dot-product-attention': {
    quickCheck: {
      question: 'Vì sao mô hình sinh văn bản kiểu GPT phải cộng Causal Mask (giá trị -1e9 ở tam giác trên) vào ma trận điểm Attention trước khi qua Softmax?',
      options: [
        {
          text: 'Để ngăn token hiện tại nhìn trộm thông tin các token tương lai chưa được sinh ra',
          isCorrect: true,
          feedback: 'Chuẩn xác! exp(-1e9) ≈ 0 đảm bảo trọng số chú ý tới token tương lai bằng 0.',
        },
        {
          text: 'Để tăng gấp đôi độ dài câu đầu vào',
          isCorrect: false,
          feedback: 'Causal mask giữ nguyên shape (T, T), không tăng độ dài câu.',
        },
        {
          text: 'Để chuyển dữ liệu từ CPU sang GPU',
          isCorrect: false,
          feedback: 'Không liên quan đến phần cứng; đây là ràng buộc nhân quả của mô hình tự hồi quy.',
        },
      ],
    },
    glossary: ['attention', 'causal_mask', 'softmax'],
  },
  'transformer-architecture-overview': {
    quickCheck: {
      question: 'Điểm mạnh của cơ chế Multi-Head Attention (chia Q, K, V thành h đầu song song) so với một đầu Attention đơn lẻ là gì?',
      options: [
        {
          text: 'Cho phép mô hình đồng thời chú ý nhiều loại quan hệ khác nhau (cú pháp, ngữ nghĩa, đại từ...)',
          isCorrect: true,
          feedback: 'Chính xác! Mỗi head chiếu sang một không gian con riêng để nắm bắt một khía cạnh ngữ cảnh khác nhau.',
        },
        {
          text: 'Loại bỏ hoàn toàn nhu cầu dùng ma trận Query và Key',
          isCorrect: false,
          feedback: 'Mỗi head vẫn dùng phép chiếu Q, K, V riêng biệt.',
        },
        {
          text: 'Làm giảm số tầng của Transformer xuống 0',
          isCorrect: false,
          feedback: 'Không đúng. Mỗi khối Transformer vẫn chứa tầng Multi-Head Attention và Feed-Forward.',
        },
      ],
    },
    glossary: ['attention', 'residual'],
  },
  'cnn-lenet-to-resnet-vision': {
    quickCheck: {
      question: 'Ưu điểm lớn nhất của Mạng tích chập CNN so với mạng MLP khi xử lý ảnh độ phân giải lớn là gì?',
      options: [
        {
          text: 'Chia sẻ bộ lọc nhỏ (Kernel) giúp giảm mạnh số tham số và giữ được cấu trúc lân cận không gian 2D',
          isCorrect: true,
          feedback: 'Chính xác! Nhờ chia sẻ trọng số cục bộ, CNN xử lý ảnh hiệu quả hơn MLP hàng trăm lần.',
        },
        {
          text: 'CNN không sử dụng phép nhân ma trận hay hàm kích hoạt ReLU',
          isCorrect: false,
          feedback: 'CNN vẫn dùng hàm kích hoạt phi tuyến (ReLU) giữa các lớp Conv.',
        },
        {
          text: 'CNN chỉ nhận ảnh đen trắng kích thước 2x2',
          isCorrect: false,
          feedback: 'CNN hỗ trợ ảnh màu RGB nhiều kích thước khác nhau.',
        },
      ],
    },
    glossary: ['cnn', 'residual', 'relu'],
  },
  'cv-iou-and-patch-vision': {
    quickCheck: {
      question: 'Nếu khung dự đoán A khớp trùng khít 100% lên khung nhãn thật B, giá trị IoU(A, B) bằng bao nhiêu?',
      options: [
        {
          text: '0.5',
          isCorrect: false,
          feedback: '0.5 chỉ mới là ngưỡng phổ biến để tính phát hiện đạt yêu cầu, chưa phải trùng khít 100%.',
        },
        {
          text: '1.0',
          isCorrect: true,
          feedback: 'Chính xác! Khi A trùng B thì Diện tích Giao = Diện tích Hợp nên IoU = 1.0.',
        },
        {
          text: '100.0',
          isCorrect: false,
          feedback: 'IoU là tỷ số nằm trong đoạn [0, 1], không tính theo thang 100.',
        },
      ],
    },
    glossary: ['iou', 'cnn'],
  },
  'tfidf-and-bleu-nlp': {
    quickCheck: {
      question: 'Trong tính toán độ chính xác n-gram của BLEU Score, vì sao phải cắt ngưỡng (Clipped Precision) số lần khớp từ theo câu tham chiếu?',
      options: [
        {
          text: 'Để tránh mô hình lặp lại vô nghĩa một từ phổ biến (vd "the the the") vẫn nhận điểm cao',
          isCorrect: true,
          feedback: 'Chính xác! Cắt ngưỡng theo số lần xuất hiện tối đa trong câu tham chiếu chặn chiêu gian lận lặp từ.',
        },
        {
          text: 'Để xóa tất cả danh từ riêng trong câu',
          isCorrect: false,
          feedback: 'Không đúng. Cắt ngưỡng chỉ giới hạn số đếm tối đa mỗi n-gram.',
        },
        {
          text: 'Để chuyển điểm BLEU sang đơn vị mét',
          isCorrect: false,
          feedback: 'BLEU Score là thang đo đánh giá dịch máy nằm trong [0, 1].',
        },
      ],
    },
    glossary: ['tfidf', 'dot_product'],
  },
  'collaborative-filtering-recsys': {
    quickCheck: {
      question: 'Khi tính điểm đánh giá trung bình của mỗi người dùng trong Adjusted Cosine Similarity, có nên gộp cả các ô có giá trị 0 (chưa đánh giá) vào mẫu số trung bình không?',
      options: [
        {
          text: 'Không! Phải bỏ qua ô chưa đánh giá vì 0 chỉ là ký hiệu thiếu dữ liệu, không phải cho 0 sao',
          isCorrect: true,
          feedback: 'Chính xác! Gộp số 0 sẽ kéo tụt điểm trung bình của người dùng xuống sai thực tế.',
        },
        {
          text: 'Có, phải chia cho toàn bộ số sản phẩm trên sàn',
          isCorrect: false,
          feedback: 'Chưa đúng. Một người dùng chỉ chấm vài sản phẩm; chia cho hàng nghìn ô 0 sẽ làm trung bình gần như bằng 0.',
        },
        {
          text: 'Thay thế toàn bộ ô chưa đánh giá bằng số 5',
          isCorrect: false,
          feedback: 'Sai. Gán 5 sẽ tạo thiên lệch giả tạo rằng người dùng thích mọi sản phẩm họ chưa từng xem.',
        },
      ],
    },
    glossary: ['collaborative_filtering', 'embedding'],
  },
  'feature-scaling-and-cv': {
    quickCheck: {
      question: 'Tại sao K-Fold Cross-Validation đánh giá mô hình đáng tin cậy hơn so với chỉ chia Train/Validation ngẫu nhiên đúng 1 lần?',
      options: [
        {
          text: 'Vì mọi mẫu đều được luân phiên kiểm định K lần giúp giảm may rủi do cách chia dữ liệu',
          isCorrect: true,
          feedback: 'Chính xác! Kết quả trung bình qua K lượt phản ánh sát hơn khả năng tổng quát hóa.',
        },
        {
          text: 'Vì K-Fold chạy nhanh hơn K lần so với chia 1 lần',
          isCorrect: false,
          feedback: 'Thực tế K-Fold phải huấn luyện mô hình K lần nên tốn thời gian hơn nhưng đánh giá chắc chắn hơn.',
        },
        {
          text: 'Vì K-Fold tự động tăng kích thước tập dữ liệu lên gấp 10',
          isCorrect: false,
          feedback: 'Số lượng mẫu dữ liệu vẫn giữ nguyên.',
        },
      ],
    },
    glossary: ['feature_scaling', 'data_leakage'],
  },
  'categorical-data-and-embeddings': {
    quickCheck: {
      question: 'Khi tập dữ liệu có 5 triệu ID người dùng hoặc từ vựng khác nhau, vì sao nên dùng Embedding thay vì One-Hot Encoding thuần túy?',
      options: [
        {
          text: 'Vì One-Hot tạo vector 5 triệu chiều toàn số 0 cực kỳ tốn RAM, còn Embedding nén gọn về vector dày đặc vài chục chiều',
          isCorrect: true,
          feedback: 'Chính xác! Embedding vừa tiết kiệm bộ nhớ vừa học được sự tương đồng ngữ nghĩa giữa các ID.',
        },
        {
          text: 'Vì Embedding không cần dữ liệu phân loại đầu vào',
          isCorrect: false,
          feedback: 'Embedding sinh ra chính để biểu diễn các đặc trưng phân loại có số lượng nhãn cực lớn (high cardinality).',
        },
        {
          text: 'Vì One-Hot không dùng được cho 3 nhãn',
          isCorrect: false,
          feedback: 'Với ít nhãn (3-20 nhãn), One-Hot Encoding hoạt động rất đơn giản và hiệu quả.',
        },
      ],
    },
    glossary: ['one_hot', 'embedding', 'feature'],
  },
  'time-series-ema-lags': {
    quickCheck: {
      question: 'Khi chia tập Train/Test cho dữ liệu chuỗi thời gian (giá điện hoặc lượng truy cập theo ngày), sai lầm nghiêm trọng cần tránh là gì?',
      options: [
        {
          text: 'Xáo trộn ngẫu nhiên (shuffle) thứ tự thời gian khiến tương lai lọt vào tập Train',
          isCorrect: true,
          feedback: 'Chuẩn xác! Luôn phải tách theo mốc thời gian: quá khứ để Train, tương lai để Test.',
        },
        {
          text: 'Tạo thêm đặc trưng trễ x_{t-1} và trung bình trượt EMA',
          isCorrect: false,
          feedback: 'Ngược lại, Lag features và EMA là những đặc trưng rất hữu ích cho dự báo chuỗi thời gian.',
        },
        {
          text: 'Dùng giá trị quá khứ để dự đoán bước tiếp theo',
          isCorrect: false,
          feedback: 'Đây chính là nguyên tắc đúng của bài toán dự báo chuỗi thời gian.',
        },
      ],
    },
    glossary: ['ema', 'data_leakage'],
  },
  'mlops-data-drift-psi': {
    quickCheck: {
      question: 'Một hệ thống chấm điểm tín dụng chạy ổn 1 năm nhưng bỗng giảm độ chính xác sau khi lãi suất thị trường biến động mạnh. Tình huống này gọi là gì?',
      options: [
        {
          text: 'Data Drift (dịch chuyển phân phối dữ liệu đầu vào thực tế so với lúc huấn luyện)',
          isCorrect: true,
          feedback: 'Chính xác! Đây là lý do MLOps cần theo dõi chỉ số PSI liên tục để cảnh báo tái huấn luyện.',
        },
        {
          text: 'Lỗi tràn số Logits của Softmax',
          isCorrect: false,
          feedback: 'Code mô hình vẫn giống hệt; nguyên nhân đến từ sự thay đổi hành vi dữ liệu ngoài đời thực.',
        },
        {
          text: 'Thiếu cột bias số 1',
          isCorrect: false,
          feedback: 'Cấu trúc mô hình không tự mất đi sau 1 năm triển khai.',
        },
      ],
    },
    glossary: ['data_drift', 'f1_score'],
  },
  'ml-fairness-and-bias': {
    quickCheck: {
      question: 'Khi kiểm toán mô hình AI xét duyệt hồ sơ giữa Nhóm A và Nhóm B, chỉ nhìn vào Accuracy chung (94%) có đủ khẳng định mô hình công bằng không?',
      options: [
        {
          text: 'Không đủ! Phải kiểm tra tách riêng từng phân nhóm (Subgroup Auditing) vì nhóm thiểu số có thể bị lỗi cao gấp nhiều lần',
          isCorrect: true,
          feedback: 'Chính xác! Một nhóm lớn chiếm đa số có thể che khuất hiệu năng kém trên nhóm nhỏ hơn trong điểm Accuracy tổng.',
        },
        {
          text: 'Đủ, miễn Accuracy chung trên 90% thì mọi nhóm đều công bằng như nhau',
          isCorrect: false,
          feedback: 'Sai. Accuracy tổng 94% vẫn có thể đi kèm tỷ lệ bỏ sót trên nhóm B cao hơn hẳn nhóm A.',
        },
        {
          text: 'Chỉ cần đổi tên cột là mô hình tự động hết thiên vị',
          isCorrect: false,
          feedback: 'Đổi tên hoặc xóa cột nhạy cảm không giải quyết được vấn đề biến đại diện (proxy bias).',
        },
      ],
    },
    glossary: ['fairness', 'f1_score'],
  },
};
