import base64
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

_TEST_DB_DIR = Path(tempfile.mkdtemp(prefix="tensorlab_pytest_"))
os.environ["TENSORLAB_DB_PATH"] = str(_TEST_DB_DIR / "test_tensorlab.db")

from app import config as app_config
from app.database import engine, init_db
from app.main import app


@pytest.fixture(scope="module")
def client():
    try:
        with TestClient(app) as c:
            yield c
    finally:
        engine.dispose()
        shutil.rmtree(_TEST_DB_DIR, ignore_errors=True)


def _login(client: TestClient, email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient):
    assert app_config.DB_PATH.name == "test_tensorlab.db"
    assert app_config.DB_PATH != (BACKEND_DIR / "tensorlab.db").resolve()
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    # Single-port Cloud Run / SPA serving checks
    dist_index = BACKEND_DIR.parent / "frontend" / "dist" / "index.html"
    if dist_index.is_file():
        root_res = client.get("/")
        assert root_res.status_code == 200
        assert "text/html" in root_res.headers.get("content-type", "")
        deep_res = client.get("/courses/math-and-optimization-ml")
        assert deep_res.status_code == 200
        assert "text/html" in deep_res.headers.get("content-type", "")
    missing_api = client.get("/api/does-not-exist")
    assert missing_api.status_code == 404


def test_auth_3_roles_jwt_alg_none_and_isolation(client: TestClient):
    # Register Student A & Student B
    email_a = "student_a_iso@tensorlab.vn"
    email_b = "student_b_iso@tensorlab.vn"
    for em, name, attempted_role in [
        (email_a, "Học viên A", "admin"),
        (email_b, "Học viên B", "instructor"),
    ]:
        r = client.post(
            "/api/auth/register",
            json={"email": em, "full_name": name, "password": "secret123", "role": attempted_role},
        )
        # Even if client sends role='admin' or 'instructor', self-registration must force 'student'
        if r.status_code == 200:
            assert r.json()["user"]["role"] == "student"
            assert r.json()["user"]["onboarding_completed"] is False

    headers_a = _login(client, email_a, "secret123")
    headers_b = _login(client, email_b, "secret123")

    # Student A submits a problem; Student B must NOT see Student A's submission in problem history
    client.post(
        "/api/problems/softmax-from-scratch/submit",
        json={"code": "def softmax(x): return x"},
        headers=headers_a,
    )
    prob_b = client.get("/api/problems/softmax-from-scratch", headers=headers_b).json()
    assert len(prob_b["submissions"]) == 0
    # Hidden tests must NOT leak solution or hidden test code
    assert prob_b["solution_code"] is None

    # Student cannot access instructor or admin endpoints
    assert client.get("/api/analytics/instructor", headers=headers_a).status_code == 403
    assert client.get("/api/admin/users", headers=headers_a).status_code == 403

    # Instructor accesses instructor analytics, NOT admin users
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")
    inst_ok = client.get("/api/analytics/instructor", headers=inst_headers)
    assert inst_ok.status_code == 200
    assert inst_ok.json()["summary"]["total_courses"] >= 6
    assert inst_ok.json()["summary"]["total_problems"] >= 26
    assert "at_risk_students" in inst_ok.json()
    assert "recommender_eval" in inst_ok.json()
    assert client.get("/api/admin/users", headers=inst_headers).status_code == 403

    # Admin accesses admin users and can provision an instructor account
    admin_headers = _login(client, "admin@tensorlab.vn", "123456")
    users_res = client.get("/api/admin/users", headers=admin_headers)
    assert users_res.status_code == 200
    assert any(u["role"] == "admin" for u in users_res.json())

    # Student and Instructor cannot call POST /api/admin/users
    new_gv_payload = {
        "email": "gv_provisioned@tensorlab.vn",
        "full_name": "Giảng viên Mới",
        "password": "password123",
        "role": "instructor",
    }
    assert client.post("/api/admin/users", json=new_gv_payload, headers=headers_a).status_code == 403
    assert client.post("/api/admin/users", json=new_gv_payload, headers=inst_headers).status_code == 403
    created_gv = client.post("/api/admin/users", json=new_gv_payload, headers=admin_headers)
    assert created_gv.status_code == 201
    assert created_gv.json()["role"] == "instructor"
    assert created_gv.json()["onboarding_completed"] is True


def test_onboarding_placement_assessment_and_course_recommendations(client: TestClient):
    email = "onboard_student@tensorlab.vn"
    reg = client.post(
        "/api/auth/register",
        json={"email": email, "full_name": "Học viên Đầu vào", "password": "password123"},
    )
    assert reg.status_code == 200
    assert reg.json()["user"]["onboarding_completed"] is False
    h = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Fetch general prerequisite self-assessment questions without quiz correct_index
    get_res = client.get("/api/onboarding/assessment", headers=h)
    assert get_res.status_code == 200
    assert get_res.json()["assessment_mode"] == "self_assessment"
    qs = get_res.json()["questions"]
    assert len(qs) == 6
    assert all("correct_index" not in q for q in qs)
    assert all("topic_label" in q and "helper_text" in q for q in qs)

    # Submit beginner self-assessment (low prior familiarity -> prework tips)
    beg_res = client.post(
        "/api/onboarding/assessment",
        json={
            "background": "none",
            "learning_goal": "foundations",
            "answers": [0, 0, 1, 1, 0, 0],
            "auto_enroll": False,
        },
        headers=h,
    )
    assert beg_res.status_code == 200
    assert beg_res.json()["determined_level"] == "beginner"
    assert len(beg_res.json()["prework_tips"]) >= 4
    assert len(beg_res.json()["recommended_courses"]) >= 2
    assert beg_res.json()["user"]["onboarding_completed"] is True

    # Submit intermediate self-assessment
    mid_res = client.post(
        "/api/onboarding/assessment",
        json={
            "background": "python_basic",
            "learning_goal": "data_science_mlops",
            "answers": [2, 2, 1, 2, 1, 1],
            "auto_enroll": False,
        },
        headers=h,
    )
    assert mid_res.status_code == 200
    assert mid_res.json()["determined_level"] == "intermediate"

    # Submit experienced self-assessment -> advanced + auto_enroll
    adv_res = client.post(
        "/api/onboarding/assessment",
        json={
            "background": "ml_experience",
            "learning_goal": "deep_learning_papers",
            "answers": [3, 3, 3, 3, 3, 3],
            "auto_enroll": True,
        },
        headers=h,
    )
    assert adv_res.status_code == 200
    assert adv_res.json()["determined_level"] == "advanced"
    assert adv_res.json()["score_pct"] == 100.0
    assert all(c["enrolled"] is True for c in adv_res.json()["recommended_courses"])

    # Dashboard reflects placement assessment summary & diagnostic baseline in radar
    dash = client.get("/api/analytics/dashboard", headers=h).json()
    assert dash["placement_assessment"]["determined_level"] == "advanced"
    assert any(m["mastery"] > 0 for m in dash["skill_mastery"])

    # Reject JWT alg: none forgery
    fake_hdr = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    fake_pay = base64.urlsafe_b64encode(b'{"sub":"1","role":"admin","exp":9999999999}').rstrip(b"=").decode()
    forged = f"{fake_hdr}.{fake_pay}."
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_profile_change_and_forgot_reset_password(client: TestClient):
    email = "reset_flow_user@tensorlab.vn"
    client.post(
        "/api/auth/register",
        json={"email": email, "full_name": "Reset Tester", "password": "oldpassword"},
    )
    h = _login(client, email, "oldpassword")

    # Update profile
    p_res = client.put("/api/auth/profile", json={"full_name": "Reset Tester Updated"}, headers=h)
    assert p_res.status_code == 200
    assert p_res.json()["full_name"] == "Reset Tester Updated"

    # Change password
    c_res = client.post(
        "/api/auth/change-password",
        json={"old_password": "oldpassword", "new_password": "newpassword1"},
        headers=h,
    )
    assert c_res.status_code == 200

    # Forgot & reset password
    f_res = client.post("/api/auth/forgot-password", json={"email": email})
    assert f_res.status_code == 200
    token = f_res.json()["reset_token"]
    assert token

    r_res = client.post(
        "/api/auth/reset-password",
        json={"token": token, "new_password": "finalpassword2"},
    )
    assert r_res.status_code == 200
    h2 = _login(client, email, "finalpassword2")
    assert client.get("/api/auth/me", headers=h2).status_code == 200


def test_courses_enrollment_lessons_and_quiz(client: TestClient):
    headers = _login(client, "hocvien@tensorlab.vn", "123456")
    courses = client.get("/api/courses", headers=headers).json()
    assert len(courses) == 6
    assert sum(c["total_lessons"] for c in courses) == 23
    for c in courses:
        assert c["total_minutes"] == c["lesson_minutes"] + c["total_problems"] * 15 + 10
        assert c["estimated_hours"] == max(1, round(c["total_minutes"] / 60))

    cid = courses[2]["id"]
    enr1 = client.post(f"/api/courses/{cid}/enroll", headers=headers)
    assert enr1.status_code == 200 and enr1.json()["enrolled"] is True
    enr2 = client.post(f"/api/courses/{cid}/enroll", headers=headers)
    assert enr2.status_code == 200 and enr2.json()["enrolled"] is False

    for c in courses:
        c_det = client.get(f"/api/courses/{c['slug']}", headers=headers).json()
        assert len(c_det["lessons"]) == c["total_lessons"]
        assert all(l.get("video_url") and l.get("video_title") for l in c_det["lessons"])
        assert len(c_det["quizzes"]) == 1
        assert len(c_det["quizzes"][0]["questions"]) == len(c_det["lessons"])

    detail = client.get(f"/api/courses/{courses[0]['slug']}", headers=headers).json()
    assert len(detail["lessons"]) == 4
    assert any(l["video_url"] == "/api/videos/tensorlab_gradient_descent.mp4" for l in detail["lessons"])
    for fname in ("tensorlab_gradient_descent.mp4", "tensorlab_linear_regression.mp4"):
        vid_res = client.get(f"/api/videos/{fname}")
        assert vid_res.status_code == 200
        assert vid_res.headers.get("content-type", "").startswith("video/mp4")

    les_id = detail["lessons"][0]["id"]
    assert client.post(f"/api/lessons/{les_id}/complete", headers=headers).status_code == 200
    assert client.post(f"/api/lessons/{les_id}/complete", headers=headers).status_code == 200

    quiz = detail["quizzes"][0]
    answers = [0] * len(quiz["questions"])
    q_res = client.post(f"/api/quizzes/{quiz['id']}/submit", json={"answers": answers}, headers=headers)
    assert q_res.status_code == 200
    assert len(q_res.json()["details"]) == len(quiz["questions"])


def test_datasets_validation_preview_and_download(client: TestClient):
    ds_list = client.get("/api/datasets").json()
    assert len(ds_list) >= 5
    detail = client.get("/api/datasets/housing_vn").json()
    assert detail["row_count"] == 200
    assert len(detail["preview"]) == 20
    assert len(detail["columns"]) == 6
    assert "price_billion_vnd" in detail["histograms"]

    dl = client.get("/api/datasets/housing_vn/download")
    assert dl.status_code == 200
    assert "area_m2" in dl.text

    # Reject non-CSV and > 5MB upload
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")
    bad_ext = client.post(
        "/api/datasets",
        data={"slug": "bad_ext", "name": "Bad", "description": "Bad"},
        files={"file": ("evil.txt", io.BytesIO(b"a,b\n1,2\n"), "text/plain")},
        headers=inst_headers,
    )
    assert bad_ext.status_code == 400

    too_big = client.post(
        "/api/datasets",
        data={"slug": "too_big", "name": "Big", "description": "Big"},
        files={"file": ("big.csv", io.BytesIO(b"a,b\n" + b"1,2\n" * (1_500_000)), "text/csv")},
        headers=inst_headers,
    )
    assert too_big.status_code == 413


def test_sandbox_all_6_attack_vectors(client: TestClient):
    # 1. Timeout (while True)
    r_timeout = client.post("/api/playground/run", json={"code": "while True:\n    pass"})
    assert r_timeout.status_code == 200
    assert r_timeout.json()["status"] == "timeout"

    # 2. Memory limit (x = [0] * (10**10))
    r_mem = client.post("/api/playground/run", json={"code": "x = [0] * (10**10)"})
    assert r_mem.status_code == 200
    assert r_mem.json()["status"] == "error"

    # 3. Read file via open (blocked by AST)
    r_open = client.post("/api/playground/run", json={"code": "print(open('../backend/app/main.py').read())"})
    assert r_open.json()["status"] == "error"
    assert "Bảo mật Sandbox" in r_open.json()["stderr"]

    # 4. Indirect getattr(__builtins__, '__imp'+'ort__')('os') (blocked by AST)
    r_attr = client.post(
        "/api/playground/run",
        json={"code": "getattr(__builtins__, '__imp' + 'ort__')('os').listdir('.')"},
    )
    assert r_attr.json()["status"] == "error"
    assert "Bảo mật Sandbox" in r_attr.json()["stderr"]

    # 5. Read external file via pandas (blocked by sys.addaudithook)
    r_pd = client.post(
        "/api/playground/run",
        json={"code": r"import pandas as pd; pd.read_csv(r'C:\Windows\win.ini', sep='\t')"},
    )
    assert r_pd.status_code == 200
    assert r_pd.json()["status"] == "error"
    assert "Bảo mật Sandbox" in r_pd.json()["stderr"]

    # 6. Massive output capped cleanly
    r_out = client.post("/api/playground/run", json={"code": "for i in range(10**5): print(i)"})
    assert r_out.status_code == 200
    assert len(r_out.json()["stdout"]) <= 20100
    assert "cắt bớt" in r_out.json()["stdout"]


def test_playground_matplotlib_and_metrics(client: TestClient):
    code = """
import numpy as np
import matplotlib.pyplot as plt

df = load_dataset("iris_flowers")
print("Rows:", len(df))
log_metrics({"accuracy": 0.96, "loss_history": [0.8, 0.4, 0.15]})

plt.figure(figsize=(4, 3))
plt.hist(df["petal_length"], bins=10)
plt.title("Petal Length")
plt.show()
"""
    r = client.post("/api/playground/run", json={"code": code, "dataset_slug": "iris_flowers"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "passed", body["stderr"]
    assert "Rows: 150" in body["stdout"]
    assert body["metrics"]["accuracy"] == 0.96
    assert len(body["plots"]) == 1


def test_all_26_seeded_problems_pass_with_solution_and_fail_with_wrong_code(client: TestClient):
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")
    stu_headers = _login(client, "hocvien@tensorlab.vn", "123456")

    problems = client.get("/api/problems", headers=stu_headers).json()
    assert len(problems) >= 26

    for p in problems:
        detail = client.get(f"/api/problems/{p['slug']}", headers=inst_headers).json()
        sol_code = detail["solution_code"]
        assert sol_code, f"Missing solution_code for {p['slug']}"

        res = client.post(
            f"/api/problems/{p['slug']}/submit",
            json={"code": sol_code},
            headers=stu_headers,
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["status"] == "passed", f"{p['slug']} failed: {data['stderr']} | {data['test_results']}"
        assert data["score"] == 100.0, f"{p['slug']} score={data['score']}"

        bad_res = client.post(
            f"/api/problems/{p['slug']}/submit",
            json={"code": detail["starter_code"]},
            headers=stu_headers,
        )
        assert bad_res.status_code == 200
        assert bad_res.json()["score"] < 100.0


def test_cold_start_recommender_leaderboard_and_baseline_eval(client: TestClient):
    # Fresh cold-start student gets valid recommendations & updates after solving
    cold_email = "cold_start_user@tensorlab.vn"
    client.post(
        "/api/auth/register",
        json={"email": cold_email, "full_name": "Học viên Mới", "password": "password123"},
    )
    cold_h = _login(client, cold_email, "password123")
    d1 = client.get("/api/analytics/dashboard", headers=cold_h).json()
    assert len(d1["skill_mastery"]) == 8
    assert len(d1["recommendations"]) > 0

    # Solve softmax-from-scratch -> must no longer recommend it
    inst_h = _login(client, "giangvien@tensorlab.vn", "123456")
    sol = client.get("/api/problems/softmax-from-scratch", headers=inst_h).json()["solution_code"]
    sub = client.post("/api/problems/softmax-from-scratch/submit", json={"code": sol}, headers=cold_h)
    assert sub.json()["status"] == "passed"

    d2 = client.get("/api/analytics/dashboard", headers=cold_h).json()
    rec_urls = [r["action_url"] for r in d2["recommendations"]]
    assert "/problems/softmax-from-scratch" not in rec_urls

    # Leaderboard & Recommender vs Baseline evaluation
    lb = client.get("/api/analytics/leaderboard").json()
    assert len(lb) >= 1 and lb[0]["rank"] == 1

    eval_res = client.get("/api/analytics/recommender-eval", headers=inst_h).json()
    assert eval_res["summary"]["adaptive_precision_at_5"] > eval_res["summary"]["random_precision_at_5"]
    assert eval_res["summary"]["adaptive_solved_leak_rate"] == 0.0


def test_instructor_crud_course_and_dataset(client: TestClient):
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")

    c_resp = client.post(
        "/api/courses",
        json={
            "slug": "pytest-temp-course",
            "title": "Khóa học Kiểm thử Pytest",
            "description": "Mô tả tạm thời",
            "level": "beginner",
            "category": "Kiểm thử",
            "skill_domain": "linear_algebra",
        },
        headers=inst_headers,
    )
    assert c_resp.status_code == 201
    cid = c_resp.json()["id"]
    l_resp = client.post(
        f"/api/courses/{cid}/lessons",
        json={
            "slug": "pytest-temp-lesson-video",
            "title": "Bài giảng Video Test",
            "content_md": "Nội dung mẫu",
            "code_example": "print(1)",
            "video_url": "https://www.youtube.com/watch?v=URjf7xObtkw",
            "video_title": "Video mẫu",
            "skill_domain": "linear_algebra",
            "order_index": 1,
        },
        headers=inst_headers,
    )
    assert l_resp.status_code == 201
    lid = l_resp.json()["id"]
    u_les = client.put(
        f"/api/lessons/{lid}",
        json={"video_url": "/api/videos/tensorlab_linear_regression.mp4", "video_title": "Đã cập nhật"},
        headers=inst_headers,
    )
    assert u_les.status_code == 200
    assert u_les.json()["video_url"] == "/api/videos/tensorlab_linear_regression.mp4"
    assert client.delete(f"/api/courses/{cid}", headers=inst_headers).status_code == 200

    csv_bytes = b"x,y\n1,2\n3,4\n5,6\n"
    u_resp = client.post(
        "/api/datasets",
        data={
            "slug": "pytest_temp_ds",
            "name": "Temp Dataset",
            "description": "Test CSV",
            "task_type": "regression",
            "target_column": "y",
        },
        files={"file": ("temp.csv", io.BytesIO(csv_bytes), "text/csv")},
        headers=inst_headers,
    )
    assert u_resp.status_code == 201
    ds_id = u_resp.json()["id"]
    assert client.delete(f"/api/datasets/{ds_id}", headers=inst_headers).status_code == 200


def test_sqlite_auto_migration_preserves_existing_users(tmp_path):
    legacy_db = tmp_path / "legacy.db"
    legacy_engine = create_engine(
        f"sqlite:///{legacy_db.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    try:
        with legacy_engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email VARCHAR(255) NOT NULL UNIQUE,
                        full_name VARCHAR(255) NOT NULL,
                        password_hash VARCHAR(512) NOT NULL,
                        role VARCHAR(32) NOT NULL DEFAULT 'student',
                        xp INTEGER NOT NULL DEFAULT 0,
                        streak_days INTEGER NOT NULL DEFAULT 1,
                        created_at DATETIME
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO users (email, full_name, password_hash, role, xp, streak_days)
                    VALUES ('legacy@tensorlab.vn', 'Legacy User', 'hash', 'student', 42, 3)
                    """
                )
            )

        init_db(legacy_engine)

        col_names = {c["name"] for c in inspect(legacy_engine).get_columns("users")}
        assert "onboarding_completed" in col_names
        assert "placement_level" in col_names

        with legacy_engine.connect() as conn:
            row = conn.execute(
                text("SELECT email, xp, onboarding_completed, placement_level FROM users WHERE email = 'legacy@tensorlab.vn'")
            ).fetchone()
        assert row is not None
        assert row[0] == "legacy@tensorlab.vn"
        assert row[1] == 42
        assert row[2] == 0
        assert row[3] == ""
    finally:
        legacy_engine.dispose()
