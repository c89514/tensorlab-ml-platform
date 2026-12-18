import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Play } from 'lucide-react';
import { apiFetch, LEVEL_LABELS } from '../api';
import { CourseSummary, DatasetSummary, ExecutionResult, ProblemSummary } from '../types';

const STAGE_DEMOS = [
  {
    id: 'attention',
    label: 'Scaled Attention',
    filename: 'attention.py',
    code: `import numpy as np

def scaled_dot_product_attention(Q, K, V, mask=None):
    d_k = Q.shape[-1]
    scores = Q @ np.swapaxes(K, -1, -2) / np.sqrt(d_k)
    if mask is not None:
        scores = scores + mask
    exp_s = np.exp(scores - np.max(scores, axis=-1, keepdims=True))
    weights = exp_s / np.sum(exp_s, axis=-1, keepdims=True)
    return weights @ V, weights

Q = np.eye(3, 4)
V = np.arange(12.0).reshape(3, 4)
out, w = scaled_dot_product_attention(Q, Q, V)
print("Output shape:", out.shape, "| Attention diag:", np.round(np.diag(w), 3))`,
  },
  {
    id: 'adam',
    label: 'Adam Optimizer',
    filename: 'adam_step.py',
    code: `import numpy as np

p = np.array([3.0, -4.0])
m, v = np.zeros(2), np.zeros(2)
for t in range(1, 101):
    g = 2.0 * p
    m = 0.9 * m + 0.1 * g
    v = 0.999 * v + 0.001 * (g ** 2)
    m_hat = m / (1.0 - 0.9 ** t)
    v_hat = v / (1.0 - 0.999 ** t)
    p = p - 0.1 * m_hat / (np.sqrt(v_hat) + 1e-8)

print("Tham số sau 100 bước Adam:", np.round(p, 4))`,
  },
  {
    id: 'drift',
    label: 'Data Drift PSI',
    filename: 'data_drift_psi.py',
    code: `import numpy as np

rng = np.random.default_rng(42)
train_dist = rng.normal(0.0, 1.0, 500)
prod_dist = rng.normal(1.8, 1.0, 500)

edges = np.linspace(train_dist.min(), train_dist.max(), 11)
edges[0], edges[-1] = -np.inf, np.inf
e_pct = np.maximum(np.histogram(train_dist, bins=edges)[0] / 500, 1e-6)
a_pct = np.maximum(np.histogram(prod_dist, bins=edges)[0] / 500, 1e-6)
psi = np.sum((a_pct - e_pct) * np.log(a_pct / e_pct))
print(f"PSI = {psi:.3f} (Cảnh báo drift khi >= 0.25)")`,
  },
];

const PAPER_TRACKS = [
  {
    slug: 'scaled-dot-product-attention',
    paper: 'Attention Is All You Need (Vaswani et al.)',
    title: 'Cơ chế Scaled Dot-Product Attention & Causal Masking',
    summary: 'Tính trọng số tự chú ý theo tỷ lệ căn bậc hai chiều ẩn và che token tương lai.',
  },
  {
    slug: 'transformers-layer-norm-pe',
    paper: 'Attention Is All You Need (Vaswani et al.)',
    title: 'Sinusoidal Positional Encoding & Layer Normalization',
    summary: 'Mã hóa vị trí tuần tự bằng sóng sin/cos và chuẩn hóa ổn định theo chiều đặc trưng.',
  },
  {
    slug: 'ddpm-forward-diffusion',
    paper: 'Denoising Diffusion Probabilistic Models (Ho et al.)',
    title: 'Lịch nhiễu tuyến tính & Khuếch tán thuận DDPM',
    summary: 'Xây dựng lịch beta và lấy mẫu trực tiếp trạng thái nhiễu ở bước thời gian t bất kỳ.',
  },
  {
    slug: 'vit-patch-embedding',
    paper: 'An Image is Worth 16x16 Words (Dosovitskiy et al.)',
    title: 'Vision Transformer Patch Embedding & CLS Token',
    summary: 'Chia ảnh thành lưới mảnh vuông, chiếu tuyến tính và ghép token phân loại ở đầu chuỗi.',
  },
];

const CAPABILITIES = [
  {
    title: 'Thực thi Python ML trực tiếp trên trình duyệt',
    desc: 'Viết mã với NumPy, Pandas, Scikit-learn và Matplotlib trong môi trường cô lập có kiểm soát bảo mật AST, không cần cài đặt cấu hình máy cá nhân.',
  },
  {
    title: 'Chấm điểm tự động qua test công khai và test ẩn',
    desc: 'Kiểm tra cả tính đúng đắn toán học, trường hợp tràn số lẫn ngưỡng hiệu năng mô hình như Accuracy, F1-Score và hệ số R² trên tập dữ liệu thực.',
  },
  {
    title: 'Trực quan hóa quá trình huấn luyện và phân phối dữ liệu',
    desc: 'Tự động hiển thị đồ thị Matplotlib, đường cong hàm mất mát, ma trận nhầm lẫn và bảng thống kê mô tả cho từng tập dữ liệu CSV.',
  },
  {
    title: 'Định hướng lộ trình học thích ứng theo năng lực',
    desc: 'Đánh giá mức độ thành thạo trên tám mảng kỹ năng học máy để gợi ý bài giảng lý thuyết còn thiếu hoặc bài tập vừa sức tiếp theo.',
  },
];

export function HomePage() {
  const [courses, setCourses] = useState<CourseSummary[]>([]);
  const [problemCount, setProblemCount] = useState<number>(26);
  const [datasetCount, setDatasetCount] = useState<number>(5);

  const [activeDemoId, setActiveDemoId] = useState<string>('attention');
  const [demoResult, setDemoResult] = useState<ExecutionResult | null>(null);
  const [runningDemo, setRunningDemo] = useState(false);

  useEffect(() => {
    apiFetch<CourseSummary[]>('/courses').then(setCourses).catch(() => {});
    apiFetch<ProblemSummary[]>('/problems').then((p) => setProblemCount(p.length)).catch(() => {});
    apiFetch<DatasetSummary[]>('/datasets').then((d) => setDatasetCount(d.length)).catch(() => {});
  }, []);

  const activeDemo = STAGE_DEMOS.find((d) => d.id === activeDemoId) || STAGE_DEMOS[0];

  const handleRunStage = async () => {
    setRunningDemo(true);
    try {
      const res = await apiFetch<ExecutionResult>('/playground/run', {
        method: 'POST',
        body: JSON.stringify({ code: activeDemo.code }),
      });
      setDemoResult(res);
    } catch {
      // ignore if offline
    } finally {
      setRunningDemo(false);
    }
  };

  return (
    <div className="bg-[#F6F7F9] text-[#0F172A]">
      {/* Opening Viewport: bleeds to y = 0 behind borderless header */}
      <section className="-mt-16 pt-28 pb-16 px-4 sm:px-6 bg-[radial-gradient(ellipse_at_top,_rgba(29,78,216,0.09),_transparent_62%)] border-b border-slate-200">
        <div className="max-w-5xl mx-auto text-center space-y-6">
          <h1
            style={{ fontSize: 'clamp(2.5rem, 5.5vw, 4.25rem)' }}
            className="font-extrabold tracking-[-0.035em] leading-[1.08] text-slate-950 max-w-4xl mx-auto"
          >
            Học máy thực hành từ công thức đến mô hình
          </h1>
          <p className="text-[16px] sm:text-[18px] text-slate-600 max-w-2xl mx-auto leading-relaxed">
            Viết thuật toán bằng Python, chạy kiểm thử tự động trên dữ liệu thực tế và theo dõi
            tiến độ năng lực ngay trên trình duyệt.
          </p>
          <div className="pt-1">
            <Link
              to="/problems"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-lg font-semibold text-[15px] bg-[#1D4ED8] hover:bg-[#1E40AF] text-white transition-colors ease-lab"
            >
              Bắt đầu luyện tập
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>

        {/* Wide Interactive Workbench Stage */}
        <div className="max-w-5xl mx-auto mt-11 rounded-xl overflow-hidden border border-slate-800 bg-[#0E1117] shadow-2xl shadow-slate-900/15">
          <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-2.5 bg-[#161B22] border-b border-slate-800">
            <div className="inline-flex rounded-lg bg-[#0E1117] p-0.5 border border-slate-800">
              {STAGE_DEMOS.map((d) => (
                <button
                  key={d.id}
                  type="button"
                  onClick={() => {
                    setActiveDemoId(d.id);
                    setDemoResult(null);
                  }}
                  className={`px-3 py-1.5 rounded-md text-[13px] font-medium transition-colors ease-lab ${
                    activeDemoId === d.id
                      ? 'bg-[#1D4ED8] text-white'
                      : 'text-slate-400 hover:text-slate-100'
                  }`}
                >
                  {d.label}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-3">
              <span className="hidden sm:inline text-[13px] font-mono text-slate-400">
                {activeDemo.filename}
              </span>
              <button
                type="button"
                onClick={handleRunStage}
                disabled={runningDemo}
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-[13px] font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 transition-colors ease-lab disabled:opacity-50"
              >
                <Play className="w-3.5 h-3.5" />
                {runningDemo ? 'Đang chạy...' : 'Chạy thử trực tiếp'}
              </button>
            </div>
          </div>

          <pre className="p-5 text-[13px] font-mono text-slate-200 overflow-x-auto leading-relaxed">
            {activeDemo.code}
          </pre>

          <div className="px-5 py-3 bg-[#090C10] border-t border-slate-800 flex flex-wrap items-center justify-between gap-2 text-[13px] font-mono">
            {demoResult ? (
              <>
                <span className="text-emerald-400">
                  {demoResult.stdout.trim() || demoResult.stderr.trim() || 'Thực thi thành công.'}
                </span>
                <span className="text-slate-400 tabular-nums">{demoResult.runtime_ms} ms</span>
              </>
            ) : (
              <>
                <span className="text-slate-400">
                  Sẵn sàng thực thi trên Python 3.13 Sandbox (NumPy, Pandas, Scikit-learn)
                </span>
                <span className="text-slate-500 tabular-nums">{problemCount} bài tập chuẩn hóa</span>
              </>
            )}
          </div>
        </div>
      </section>

      {/* Section 2: Asymmetric 12-col editorial split */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-20 border-b border-slate-200">
        <div className="grid lg:grid-cols-12 gap-10 items-start">
          <div className="lg:col-span-4 space-y-3">
            <h2 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.025em] leading-tight text-slate-950">
              Hệ thống đào tạo học máy khép kín
            </h2>
            <p className="text-[15px] text-slate-600 max-w-[40ch]">
              Kết nối liền mạch giữa bài giảng toán học, thực hành lập trình và đánh giá năng lực.
            </p>
          </div>

          <div className="lg:col-span-8 divide-y divide-slate-200 border-t border-b border-slate-200">
            {CAPABILITIES.map((cap) => (
              <div key={cap.title} className="py-5 grid sm:grid-cols-12 gap-3 sm:gap-6">
                <h3 className="sm:col-span-5 font-semibold text-[16px] text-slate-950">
                  {cap.title}
                </h3>
                <p className="sm:col-span-7 text-[15px] text-slate-600 leading-relaxed">
                  {cap.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Section 3: Paper Tracks Editorial Index */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-20 border-b border-slate-200">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <h2 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.025em] text-slate-950">
              Tái hiện kiến trúc từ bài báo nghiên cứu
            </h2>
            <p className="text-[15px] text-slate-600 mt-1.5">
              Lập trình lại từng thành phần cốt lõi của Transformer, DDPM và Vision Transformer.
            </p>
          </div>
          <Link
            to="/problems"
            className="text-[14px] font-semibold text-[#1D4ED8] hover:text-[#1E40AF] inline-flex items-center gap-1 transition-colors ease-lab"
          >
            Xem toàn bộ {problemCount} bài tập <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl divide-y divide-slate-200">
          {PAPER_TRACKS.map((pt) => (
            <Link
              key={pt.slug}
              to={`/problems/${pt.slug}`}
              className="group flex flex-col md:flex-row md:items-center justify-between gap-4 px-6 py-5 hover:bg-slate-50 transition-colors ease-lab"
            >
              <div className="space-y-1">
                <div className="text-[13px] font-medium text-slate-500">{pt.paper}</div>
                <h3 className="text-[16px] font-bold text-slate-950 group-hover:text-[#1D4ED8] transition-colors ease-lab">
                  {pt.title}
                </h3>
                <p className="text-[14px] text-slate-600">{pt.summary}</p>
              </div>
              <span className="inline-flex items-center gap-1.5 text-[14px] font-semibold text-[#1D4ED8] shrink-0">
                Mở bài tập <ArrowRight className="w-4 h-4" />
              </span>
            </Link>
          ))}
        </div>
      </section>

      {/* Section 4: Featured Courses */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-20">
        <div className="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <h2 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.025em] text-slate-950">
              Lộ trình khóa học trọng tâm
            </h2>
            <p className="text-[15px] text-slate-600 mt-1.5">
              Hệ thống bài giảng công thức LaTeX, ví dụ chạy thử và bài kiểm tra trắc nghiệm.
            </p>
          </div>
          <Link
            to="/courses"
            className="text-[14px] font-semibold text-[#1D4ED8] hover:text-[#1E40AF] inline-flex items-center gap-1 transition-colors ease-lab"
          >
            Xem tất cả {courses.length || 6} khóa học <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {courses.map((c) => (
            <Link
              key={c.id}
              to={`/courses/${c.slug}`}
              className="group bg-white border border-slate-200 hover:border-[#1D4ED8]/50 rounded-xl overflow-hidden flex flex-col transition-colors ease-lab"
            >
              <div className={`h-1.5 bg-gradient-to-r ${c.thumbnail_color}`} />
              <div className="p-6 flex-1 flex flex-col">
                <div className="text-[13px] font-medium text-slate-500 mb-2 tabular-nums">
                  {LEVEL_LABELS[c.level] || c.level} · {c.estimated_hours} giờ · {c.total_lessons} bài giảng
                </div>
                <h3 className="text-[17px] font-bold text-slate-950 group-hover:text-[#1D4ED8] transition-colors ease-lab mb-2">
                  {c.title}
                </h3>
                <p className="text-[14px] text-slate-600 leading-relaxed flex-1 line-clamp-3">
                  {c.description}
                </p>
                <div className="mt-5 pt-3.5 border-t border-slate-100 flex items-center justify-between text-[13px] text-slate-600 tabular-nums">
                  <span>{c.total_problems} bài lập trình</span>
                  <span className="font-semibold text-[#1D4ED8]">Vào học</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Section 5: Full-bleed Dark Ink Closing Band */}
      <section className="bg-[#0F172A] text-white py-16 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <h2 className="text-[24px] sm:text-[28px] font-bold tracking-[-0.025em]">
              Thực hành phân tích trên {datasetCount} bộ dữ liệu CSV thực tế
            </h2>
            <p className="text-[15px] text-slate-300 leading-relaxed">
              Xem trước cấu trúc cột, biểu đồ phân phối và nạp trực tiếp vào bài làm bằng hàm{' '}
              <code className="font-mono text-sky-300">load_dataset()</code>.
            </p>
          </div>
          <Link
            to="/datasets"
            className="inline-flex items-center gap-2 px-5 py-3 rounded-lg font-semibold text-[14px] bg-white hover:bg-slate-100 text-slate-950 transition-colors ease-lab shrink-0 self-start md:self-auto"
          >
            Khám phá kho dữ liệu
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </section>
    </div>
  );
}
