---
name: tensorlab-problem-authoring
description: Author, seed, and verify new TensorTonic-style Machine Learning coding problems, courses, quizzes, and CSV datasets for TensorLab. Use when adding ML exercises, paper implementation tracks, or practice datasets.
---

# TensorLab Problem, Course & Dataset Authoring

Use this workflow whenever adding new Machine Learning / Deep Learning / MLOps coding problems, courses, lessons, quizzes, or CSV datasets to **TensorLab**.

## 1. Where Content Lives

- **Core seed & CSV generator**: `backend/app/seed.py`
- **TensorTonic-inspired expansion pack**: `backend/app/seed_tensortonic.py` (`EXTRA_COURSES_DATA`, `EXTRA_TENSORTONIC_PROBLEMS`)
- **Skill domains & prerequisites DAG**: `backend/app/recommender.py` (`SKILL_DOMAINS`)
- **Practice CSV files**: `backend/datasets/*.csv`

## 2. Valid `skill_domain` Keys

Always use one of the 8 keys defined in `backend/app/recommender.py`:
- `linear_algebra` — Toán học & Xác suất
- `preprocessing` — Tiền xử lý & Chuỗi thời gian
- `optimization` — Tối ưu hóa & Hàm mất mát
- `supervised_ml` — Học máy Có giám sát
- `unsupervised_ml` — Học không giám sát
- `evaluation` — Đánh giá & MLOps
- `nlp_cv` — NLP, CV & Hệ gợi ý
- `deep_learning` — Deep Learning & Kiến trúc

Keep `frontend/src/api.ts` (`DOMAIN_LABELS`) and `frontend/src/pages/ProblemsPage.tsx` (`TRACK_TABS`) aligned if you ever introduce a new domain.

## 3. Coding Problem Schema & Authoring Rules

Each entry in `EXTRA_TENSORTONIC_PROBLEMS` (or `problems_data` in `seed.py`) must include:

- `slug`: unique kebab-case identifier (e.g., `adam-optimizer-step`).
- `title`: Vietnamese title, prefixed with `Paper <Name>: ...` when part of a research paper track.
- `difficulty`: `"beginner"` | `"intermediate"` | `"advanced"`.
- `category`: concise Vietnamese label, or `"Paper: <PaperName>"` so the UI highlights it under the **Paper Tracks** tab.
- `skill_domain`: one of the 8 valid domain keys above.
- `course_slug` / `lesson_slug` / `dataset_slug`: optional foreign-key links to seed objects.
- `prerequisites`: list of `skill_domain` strings used by the adaptive recommender.
- `description_md`: clear Vietnamese problem statement with KaTeX math (`$...$` and `$$...$$`). Avoid em-dashes in UI copy.
- `starter_code`: clean function signature(s) with type hints and imports.
- `solution_code`: complete, deterministic reference implementation that scores `100/100`.
- `hints`: 1–3 concise Vietnamese step-by-step hints.
- `test_cases`: list of `{name, is_hidden, weight, code}` dicts:
  - Sum of `weight` across test cases MUST equal `100`.
  - Include at least 2 public tests (`is_hidden: False`) and 1 hidden edge-case/metric-threshold test (`is_hidden: True`).

## 4. Python Sandbox & NumPy 2.3 Compatibility Rules

User code and test cases execute inside `backend/app/sandbox.py`:
- **Allowed scientific libraries**: `numpy` (`np`), `pandas` (`pd`), `matplotlib.pyplot` (`plt`), `scipy`, `scikit-learn`, and safe stdlib (`math`, `collections`, `itertools`, `functools`, `random`).
- **Pre-injected helpers**: `load_dataset(slug)` returns a `pandas.DataFrame` from `backend/datasets/`; `log_metrics(dict)` records scalar metrics, `loss_history`, or `confusion_matrix`.
- **Forbidden inside sandbox** (blocked by AST guard): `os`, `sys`, `subprocess`, `pathlib`, `open()`, `eval()`, `exec()`, `getattr()`, `__globals__`. Never use these in `solution_code` or `test_cases`.
- **NumPy 2.3 compatibility**: `np.trapz` is removed in NumPy 2.x; always use `np.trapezoid`.
- **Numerical stability**: Test cases should verify edge cases like `log(0)`, `exp(1000)`, zero standard deviation columns, or empty inputs without producing `NaN`/`Inf`.
- **Runtime budget**: Each problem submission must complete well under `SANDBOX_TIMEOUT_SECONDS = 15`.

## 5. Idempotent Seeding & Mandatory Verification

Because `seed_database(db)` in `backend/app/seed.py` runs idempotent per-slug upserts on startup:
1. New slugs added to `EXTRA_COURSES_DATA` or `EXTRA_TENSORTONIC_PROBLEMS` are automatically inserted on the next server start.
2. When modifying existing problems in development, reset `backend/tensorlab.db` before re-testing.
3. Update `backend/tests/test_api.py` assertions if total problem or course counts are asserted, and run:

```powershell
cd backend; python -m pytest tests/test_api.py -v
```

Verify that **every** seeded problem scores `100.0` (`status == "passed"`) when submitting its `solution_code` and `< 100.0` when submitting its `starter_code`.
