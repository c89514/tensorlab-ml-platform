import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Database } from 'lucide-react';
import { apiFetch } from '../api';
import { CodeWorkbench } from '../components/CodeWorkbench';
import { DatasetSummary, ExecutionResult } from '../types';

const TEMPLATES: { id: string; label: string; dataset: string; code: string }[] = [
  {
    id: 'python',
    label: 'Prework: Python cơ bản',
    dataset: '',
    code: `# Bài tập chuẩn bị (Google MLCC Prework): Ôn nhanh Python cơ bản
samples = [(50, 2.5), (80, 4.0), (100, 5.2)]

def estimate_price(area_m2: float, weight: float = 0.05) -> float:
    return weight * area_m2

for area, real_price in samples:
    pred = estimate_price(area)
    print(f"Diện tích {area} m2 -> Dự đoán: {pred:.2f} tỷ (Thực tế: {real_price} tỷ)")

errors = [abs(real - estimate_price(area)) for area, real in samples]
print("Sai số trung bình:", round(sum(errors) / len(errors), 3))`,
  },
  {
    id: 'numpy',
    label: 'Prework: NumPy siêu tốc',
    dataset: '',
    code: `# Bài tập chuẩn bị (Google MLCC Prework): Làm quen NumPy Vector & Ma trận
import numpy as np

X = np.array([[50.0, 2.0], [80.0, 3.0], [100.0, 4.0]])
w = np.array([0.045, 0.25])
b = 0.1

preds = X @ w + b
print("Shape ma trận X:", X.shape, "| Shape w:", w.shape)
print("Dự đoán hàng loạt (Broadcasting):", np.round(preds, 3))
print("Trung bình từng cột:", X.mean(axis=0, keepdims=True))`,
  },
  {
    id: 'pandas',
    label: 'Prework: Pandas đọc CSV',
    dataset: 'housing_vn',
    code: `# Bài tập chuẩn bị (Google MLCC Prework): Đọc & khám phá CSV bằng Pandas
import pandas as pd

df = load_dataset("housing_vn")
print("Số dòng, số cột:", df.shape)
print("\\n5 dòng đầu tiên:")
print(df.head())
print("\\nThống kê mô tả các cột số:")
print(df.describe().round(2))`,
  },
  {
    id: 'housing',
    label: 'Hồi quy Giá nhà VN + Biểu đồ',
    dataset: 'housing_vn',
    code: `import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score

df = load_dataset("housing_vn")
X = df[["area_m2", "bedrooms", "bathrooms", "distance_center_km", "age_years"]].values
y = df["price_billion_vnd"].values

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)
model = Ridge(alpha=1.0).fit(X_tr, y_tr)
preds = model.predict(X_te)

mse = mean_squared_error(y_te, preds)
r2 = r2_score(y_te, preds)
print(f"MSE = {mse:.4f} | R2 = {r2:.4f}")
log_metrics({"mse": round(mse, 4), "r2": round(r2, 4)})

plt.figure(figsize=(6, 4))
plt.scatter(y_te, preds, alpha=0.75, color="#1d4ed8")
plt.plot([y.min(), y.max()], [y.min(), y.max()], "r--", label="Lý tưởng")
plt.xlabel("Giá thực tế (tỷ VNĐ)")
plt.ylabel("Giá dự đoán (tỷ VNĐ)")
plt.title("Dự đoán Giá nhà đô thị Việt Nam")
plt.legend()
plt.grid(alpha=0.3)
plt.show()`,
  },
  {
    id: 'iris',
    label: 'Phân loại Iris + Confusion Matrix',
    dataset: 'iris_flowers',
    code: `from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

df = load_dataset("iris_flowers")
X = df[["sepal_length", "sepal_width", "petal_length", "petal_width"]].values
y = df["species"].values

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
clf = Pipeline([("scaler", StandardScaler()), ("rf", RandomForestClassifier(n_estimators=80, random_state=42))])
clf.fit(X_tr, y_tr)
pred = clf.predict(X_te)

acc = accuracy_score(y_te, pred)
cm = confusion_matrix(y_te, pred)
print(f"Accuracy trên tập test: {acc*100:.2f}%")
log_metrics({
    "accuracy": round(float(acc), 4),
    "confusion_matrix": cm.tolist(),
    "labels": ["setosa", "versicolor", "virginica"]
})`,
  },
  {
    id: 'kmeans',
    label: 'Phân cụm Khách hàng K-Means',
    dataset: 'mall_customers',
    code: `import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

df = load_dataset("mall_customers")
X = df[["annual_income_k", "spending_score"]].values

km = KMeans(n_clusters=5, n_init=10, random_state=42)
labels = km.fit_predict(X)
log_metrics({"inertia": round(float(km.inertia_), 2)})
print("Tâm các cụm:\\n", km.cluster_centers_.round(1))

plt.figure(figsize=(6, 4))
plt.scatter(X[:, 0], X[:, 1], c=labels, cmap="viridis", s=35, alpha=0.8)
plt.scatter(km.cluster_centers_[:, 0], km.cluster_centers_[:, 1], c="red", marker="X", s=160, label="Tâm cụm")
plt.xlabel("Thu nhập năm (k$)")
plt.ylabel("Điểm chi tiêu (1-100)")
plt.title("Phân khúc Khách hàng TTTM (K=5)")
plt.legend()
plt.show()`,
  },
  {
    id: 'gd',
    label: 'Trực quan hóa Gradient Descent',
    dataset: '',
    code: `import numpy as np
import matplotlib.pyplot as plt

x = -4.5
lr = 0.12
losses = []
for step in range(30):
    loss = (x - 2.0) ** 2 + 1.0
    losses.append(float(loss))
    grad = 2.0 * (x - 2.0)
    x -= lr * grad

print(f"Nghiệm hội tụ x = {x:.5f}, f(x) = {losses[-1]:.5f}")
log_metrics({"loss_history": losses, "loss": round(losses[-1], 5)})

plt.figure(figsize=(6, 3.5))
plt.plot(losses, marker="o", markersize=3, color="#1d4ed8")
plt.title("Quá trình giảm Loss qua 30 bước Gradient Descent")
plt.xlabel("Bước lặp")
plt.ylabel("f(x)")
plt.grid(alpha=0.3)
plt.show()`,
  },
];

export function PlaygroundPage() {
  const [searchParams] = useSearchParams();
  const [datasets, setDatasets] = useState<DatasetSummary[]>([]);
  const tplParam = searchParams.get('template');
  const dsParam = searchParams.get('dataset');
  const matchedTpl = tplParam ? TEMPLATES.find((t) => t.id === tplParam) : undefined;

  const [selectedDataset, setSelectedDataset] = useState<string>(
    dsParam || (matchedTpl ? matchedTpl.dataset : TEMPLATES[0].dataset)
  );
  const [activeTemplate, setActiveTemplate] = useState<string>(
    dsParam ? '' : (matchedTpl ? matchedTpl.id : TEMPLATES[0].id)
  );
  const [code, setCode] = useState<string>(() => {
    if (dsParam) {
      return `import pandas as pd\nimport matplotlib.pyplot as plt\n\ndf = load_dataset("${dsParam}")\nprint("Kích thước:", df.shape)\nprint(df.head())\nprint("\\nThống kê mô tả:")\nprint(df.describe().round(2))\n`;
    }
    return matchedTpl ? matchedTpl.code : TEMPLATES[0].code;
  });
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<ExecutionResult | null>(null);

  useEffect(() => {
    apiFetch<DatasetSummary[]>('/datasets').then(setDatasets).catch(() => {});
  }, []);

  const handleRun = async () => {
    setRunning(true);
    try {
      const res = await apiFetch<ExecutionResult>('/playground/run', {
        method: 'POST',
        body: JSON.stringify({ code, dataset_slug: selectedDataset || null }),
      });
      setResult(res);
    } finally {
      setRunning(false);
    }
  };

  const applyTemplate = (tpl: (typeof TEMPLATES)[number]) => {
    setActiveTemplate(tpl.id);
    setSelectedDataset(tpl.dataset);
    setCode(tpl.code);
    setResult(null);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 space-y-4">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.02em] text-slate-950">
            ML Sandbox Playground
          </h1>
          <p className="text-[14px] text-slate-600 mt-1">
            Thử nghiệm tự do mô hình Học máy, vẽ biểu đồ Matplotlib và theo dõi chỉ số trực tiếp trên trình duyệt.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Database className="w-4 h-4 text-[#1D4ED8]" />
          <select
            value={selectedDataset}
            onChange={(e) => setSelectedDataset(e.target.value)}
            className="px-3 py-2 rounded-lg bg-white border border-slate-300 text-[13px] text-slate-800 focus:outline-none focus:border-[#1D4ED8]"
          >
            <option value="">Không gắn dataset mặc định</option>
            {datasets.map((d) => (
              <option key={d.slug} value={d.slug}>
                {d.name} ({d.slug})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Connected Segmented Starter Templates */}
      <div className="overflow-x-auto pb-1">
        <div className="inline-flex bg-slate-100 p-1 rounded-lg border border-slate-200 whitespace-nowrap">
          {TEMPLATES.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => applyTemplate(t)}
              className={`px-3 py-1.5 rounded-md text-[13px] font-medium transition-colors ease-lab ${
                activeTemplate === t.id
                  ? 'bg-white text-slate-950 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <CodeWorkbench
        code={code}
        onChange={setCode}
        onRun={handleRun}
        running={running}
        result={result}
        showSubmit={false}
        editorHeight="400px"
      />
    </div>
  );
}
