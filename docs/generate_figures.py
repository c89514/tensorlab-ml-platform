from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = Path(__file__).resolve().parent / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False


def _box(ax, x, y, w, h, title, lines=None, fc="#FFFFFF", ec="#1D4ED8", title_color="#0F172A", lw=1.6):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(patch)
    if lines:
        ax.text(x + w / 2, y + h - 0.045, title, ha="center", va="top",
                fontsize=9.5, fontweight="bold", color=title_color, zorder=3)
        body = "\n".join(lines)
        ax.text(x + w / 2, y + h - 0.085, body, ha="center", va="top",
                fontsize=7.8, color="#334155", linespacing=1.35, zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=title_color, zorder=3)


def _arrow(ax, x1, y1, x2, y2, label="", color="#475569"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>", mutation_scale=13,
        linewidth=1.4, color=color, zorder=1
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.015, label, ha="center", va="bottom",
                fontsize=7.5, color="#1E40AF",
                bbox=dict(boxstyle="round,pad=0.15", fc="#F8FAFC", ec="none"), zorder=4)


def gen_fig1_architecture():
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(0.5, 0.96, "KIẾN TRÚC TỔNG THỂ 3 TẦNG HỆ THỐNG TENSORLAB",
            ha="center", va="top", fontsize=12.5, fontweight="bold", color="#0F172A")

    # Tier 1: Frontend
    _box(ax, 0.04, 0.70, 0.92, 0.21, "TẦNG TRÌNH BÀY (Client — React 19 + TypeScript + Vite + Tailwind CSS v4)",
         fc="#EFF6FF", ec="#1D4ED8", lw=1.8)
    _box(ax, 0.06, 0.725, 0.20, 0.125, "Khóa học & Quiz", ["Markdown + KaTeX", "Chạy ví dụ trực tiếp"], fc="#FFFFFF", ec="#93C5FD")
    _box(ax, 0.285, 0.725, 0.21, 0.125, "IDE & Playground", ["Monaco Editor (Python)", "Console + Plots + Tests"], fc="#FFFFFF", ec="#93C5FD")
    _box(ax, 0.52, 0.725, 0.20, 0.125, "Kho Dữ liệu CSV", ["Preview bảng 20 dòng", "Histogram & Thống kê"], fc="#FFFFFF", ec="#93C5FD")
    _box(ax, 0.745, 0.725, 0.195, 0.125, "Dashboard & Giảng viên", ["Radar 8 năng lực", "Đề xuất AI & Quản trị"], fc="#FFFFFF", ec="#93C5FD")

    # Tier 2: Backend API
    _box(ax, 0.04, 0.38, 0.92, 0.23, "TẦNG NGHIỆP VỤ & API (FastAPI + Pydantic v2 + SQLAlchemy 2.0)",
         fc="#F8FAFC", ec="#0F172A", lw=1.6)
    _box(ax, 0.06, 0.405, 0.16, 0.135, "Auth Router", ["PBKDF2-SHA256", "JWT HS256 (stdlib)", "Role Student/Inst"], fc="#FFFFFF", ec="#CBD5E1")
    _box(ax, 0.24, 0.405, 0.17, 0.135, "Courses Router", ["CRUD Khóa học/Bài", "Tiến độ & Auto-Quiz"], fc="#FFFFFF", ec="#CBD5E1")
    _box(ax, 0.43, 0.405, 0.18, 0.135, "Problems Router", ["Run / Submit / Grade", "Playground API"], fc="#FFFFFF", ec="#CBD5E1")
    _box(ax, 0.63, 0.405, 0.15, 0.135, "Datasets Router", ["Preview & Stats", "Upload / Download CSV"], fc="#FFFFFF", ec="#CBD5E1")
    _box(ax, 0.80, 0.405, 0.14, 0.135, "Analytics Router", ["Skill Mastery 8D", "Adaptive Recs"], fc="#FFFFFF", ec="#CBD5E1")

    # Tier 3: Execution & Storage
    _box(ax, 0.04, 0.06, 0.44, 0.23, "PYTHON ML SANDBOX (Cô lập Subprocess)",
         ["1. AST Security Guard (chặn os, sys, open, eval...)",
          "2. Subprocess timeout 15s + PYTHONUTF8 + Agg",
          "3. NumPy, Pandas, SciPy, Scikit-learn, Matplotlib",
          "4. Chấm điểm public + hidden test theo trọng số"],
         fc="#ECFDF5", ec="#059669", lw=1.6)
    _box(ax, 0.52, 0.06, 0.44, 0.23, "LƯU TRỮ DỮ LIỆU & ENGINE ĐỀ XUẤT",
         ["SQLite (tensorlab.db): 9 bảng ORM quan hệ",
          "Kho dữ liệu thực hành: backend/datasets/*.csv",
          "Adaptive Recommender: DAG tiên quyết 8 miền",
          "Seed tự động: 6 khóa, 18 bài, 26 bài tập ML"],
         fc="#F8FAFC", ec="#475569", lw=1.6)

    _arrow(ax, 0.50, 0.70, 0.50, 0.615, "HTTP JSON / REST (/api/*)", "#1D4ED8")
    _arrow(ax, 0.50, 0.38, 0.28, 0.295, "Thực thi & Chấm mã", "#059669")
    _arrow(ax, 0.65, 0.38, 0.74, 0.295, "Truy vấn ORM & CSV", "#475569")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig1_architecture.png", dpi=180)
    plt.close(fig)


def gen_fig2_erd():
    fig, ax = plt.subplots(figsize=(11, 6.6), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(0.5, 0.965, "SƠ ĐỒ THỰC THỂ LIÊN KẾT CƠ SỞ DỮ LIỆU (9 BẢNG)",
            ha="center", va="top", fontsize=12.5, fontweight="bold", color="#0F172A")

    _box(ax, 0.04, 0.62, 0.20, 0.27, "users",
         ["PK id", "email (unique)", "full_name, password_hash", "role (student|instructor)", "xp, streak_days, created_at"],
         fc="#EFF6FF", ec="#1D4ED8")
    _box(ax, 0.30, 0.65, 0.21, 0.24, "courses",
         ["PK id", "slug (unique), title", "level, skill_domain", "estimated_hours, order_index", "FK created_by -> users.id"],
         fc="#FFFFFF", ec="#0F172A")
    _box(ax, 0.57, 0.65, 0.20, 0.24, "lessons",
         ["PK id", "FK course_id -> courses.id", "slug (unique), title", "content_md, code_example", "skill_domain, order_index"],
         fc="#FFFFFF", ec="#0F172A")
    _box(ax, 0.80, 0.67, 0.17, 0.20, "lesson_progress",
         ["PK id", "FK user_id", "FK lesson_id", "completed, completed_at"],
         fc="#ECFDF5", ec="#059669")

    _box(ax, 0.30, 0.35, 0.21, 0.22, "quizzes",
         ["PK id", "FK course_id -> courses.id", "title, skill_domain", "questions_json"],
         fc="#FFFFFF", ec="#475569")
    _box(ax, 0.04, 0.33, 0.20, 0.22, "quiz_attempts",
         ["PK id", "FK user_id -> users.id", "FK quiz_id -> quizzes.id", "score, correct_count", "answers_json"],
         fc="#ECFDF5", ec="#059669")

    _box(ax, 0.57, 0.32, 0.21, 0.25, "problems",
         ["PK id", "FK course_id, lesson_id", "FK dataset_id -> datasets.id", "slug, difficulty, skill_domain", "starter_code, test_cases_json"],
         fc="#EFF6FF", ec="#1D4ED8")
    _box(ax, 0.80, 0.34, 0.17, 0.22, "datasets",
         ["PK id", "slug, name, filename", "task_type, target_column", "row_count, col_count"],
         fc="#FFFFFF", ec="#475569")
    _box(ax, 0.30, 0.05, 0.48, 0.21, "submissions",
         ["PK id | FK user_id -> users.id | FK problem_id -> problems.id",
          "code, status (passed|failed|error|timeout), score, passed_tests, total_tests",
          "runtime_ms, stdout, stderr, test_results_json, metrics_json, plots_json"],
         fc="#ECFDF5", ec="#059669")

    _arrow(ax, 0.24, 0.77, 0.30, 0.77, "1:N")
    _arrow(ax, 0.51, 0.77, 0.57, 0.77, "1:N")
    _arrow(ax, 0.77, 0.77, 0.80, 0.77, "1:N")
    _arrow(ax, 0.40, 0.65, 0.40, 0.57, "1:N")
    _arrow(ax, 0.30, 0.44, 0.24, 0.44, "1:N")
    _arrow(ax, 0.14, 0.62, 0.14, 0.55, "1:N")
    _arrow(ax, 0.67, 0.65, 0.67, 0.57, "1:N")
    _arrow(ax, 0.80, 0.45, 0.78, 0.45, "1:N")
    _arrow(ax, 0.14, 0.33, 0.30, 0.16, "1:N")
    _arrow(ax, 0.67, 0.32, 0.60, 0.26, "1:N")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig2_erd.png", dpi=180)
    plt.close(fig)


def gen_fig3_sandbox_flow():
    fig, ax = plt.subplots(figsize=(11, 5.0), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(0.5, 0.95, "LUỒNG THỰC THI & CHẤM BÀI TỰ ĐỘNG 2 LỚP TRONG PYTHON ML SANDBOX",
            ha="center", va="top", fontsize=12, fontweight="bold", color="#0F172A")

    _box(ax, 0.03, 0.54, 0.16, 0.28, "1. Mã nguồn",
         ["Code Python", "từ Monaco Editor", "(Run / Submit)"], fc="#FFFFFF", ec="#475569")
    _box(ax, 0.23, 0.54, 0.20, 0.28, "2. AST Guard",
         ["ast.parse(code)", "Chặn os, sys, open", "Chặn eval, __globals__"], fc="#FEF2F2", ec="#DC2626")
    _box(ax, 0.47, 0.54, 0.23, 0.28, "3. Subprocess Cô lập",
         ["Tempdir riêng biệt", "Timeout 15 giây", "MPLBACKEND=Agg", "load_dataset, log_metrics"], fc="#EFF6FF", ec="#1D4ED8")
    _box(ax, 0.74, 0.54, 0.23, 0.28, "4. Auto-Grader",
         ["Chạy public + hidden test", "Ẩn chi tiết test ẩn", "Tính điểm trọng số (0-100)"], fc="#ECFDF5", ec="#059669")

    _box(ax, 0.23, 0.12, 0.20, 0.25, "Từ chối thực thi",
         ["Trả status='error'", "Cảnh báo bảo mật AST"], fc="#FFF1F2", ec="#E11D48")
    _box(ax, 0.55, 0.12, 0.42, 0.25, "5. Phản hồi & Cập nhật Năng lực",
         ["Lưu Submission (score, runtime_ms, metrics, plots PNG)",
          "Cộng XP (lần đạt đầu) & cập nhật Skill Mastery"],
         fc="#F8FAFC", ec="#0F172A")

    _arrow(ax, 0.19, 0.68, 0.23, 0.68)
    _arrow(ax, 0.43, 0.68, 0.47, 0.68, "Hợp lệ")
    _arrow(ax, 0.33, 0.54, 0.33, 0.37, "Vi phạm", "#DC2626")
    _arrow(ax, 0.70, 0.68, 0.74, 0.68, "ns kết quả")
    _arrow(ax, 0.85, 0.54, 0.78, 0.37, "result.json")

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig3_sandbox_flow.png", dpi=180)
    plt.close(fig)


def gen_fig4_recommender():
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(0.5, 0.96, "ĐỒ THỊ TIÊN QUYẾT 8 MẢNG KỸ NĂNG & ĐỘNG CƠ ĐỀ XUẤT THÍCH ỨNG",
            ha="center", va="top", fontsize=12, fontweight="bold", color="#0F172A")

    # Root domains
    _box(ax, 0.05, 0.66, 0.22, 0.16, "linear_algebra", ["Toán học & Xác suất", "(Nền tảng gốc)"], fc="#EFF6FF", ec="#1D4ED8")
    _box(ax, 0.05, 0.38, 0.22, 0.16, "preprocessing", ["Tiền xử lý & Chuỗi thời gian", "(Nền tảng gốc)"], fc="#EFF6FF", ec="#1D4ED8")

    # Tier 2
    _box(ax, 0.36, 0.76, 0.23, 0.14, "optimization", ["Tối ưu hóa & Hàm mất mát"], fc="#FFFFFF", ec="#0F172A")
    _box(ax, 0.36, 0.55, 0.23, 0.14, "unsupervised_ml", ["Học không giám sát"], fc="#FFFFFF", ec="#0F172A")
    _box(ax, 0.36, 0.33, 0.23, 0.14, "nlp_cv", ["NLP, CV & Hệ gợi ý"], fc="#FFFFFF", ec="#0F172A")

    # Tier 3
    _box(ax, 0.69, 0.76, 0.26, 0.14, "supervised_ml", ["Học máy Có giám sát"], fc="#ECFDF5", ec="#059669")
    _box(ax, 0.69, 0.55, 0.26, 0.14, "evaluation", ["Đánh giá & MLOps"], fc="#ECFDF5", ec="#059669")
    _box(ax, 0.69, 0.33, 0.26, 0.14, "deep_learning", ["Deep Learning & Kiến trúc"], fc="#ECFDF5", ec="#059669")

    # Formula & Priority banner
    _box(ax, 0.05, 0.06, 0.90, 0.19, "CÔNG THỨC ĐÁNH GIÁ & XẾP HẠNG GỢI Ý",
         ["Mastery(domain) = 0.70 × Điểm Code (điều chỉnh số lần thử) + 0.20 × Điểm Quiz + 0.10 × Tỷ lệ Bài giảng",
          "Thứ tự ưu tiên: (1) Bài tập chưa đạt cần củng cố  →  (2) Bài giảng lý thuyết tại mảng < 55%  →  (3) Bài tập ZPD đủ điều kiện tiên quyết  →  (4) Quiz chưa làm"],
         fc="#F8FAFC", ec="#475569")

    _arrow(ax, 0.27, 0.76, 0.36, 0.82)
    _arrow(ax, 0.27, 0.72, 0.36, 0.62)
    _arrow(ax, 0.27, 0.69, 0.36, 0.41)
    _arrow(ax, 0.27, 0.45, 0.36, 0.39)
    _arrow(ax, 0.59, 0.83, 0.69, 0.83)
    _arrow(ax, 0.82, 0.76, 0.82, 0.69)
    _arrow(ax, 0.59, 0.80, 0.69, 0.42)
    _arrow(ax, 0.87, 0.76, 0.87, 0.47)

    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig4_recommender_domains.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    gen_fig1_architecture()
    gen_fig2_erd()
    gen_fig3_sandbox_flow()
    gen_fig4_recommender()
    print("Generated 4 figures in", OUT_DIR)
