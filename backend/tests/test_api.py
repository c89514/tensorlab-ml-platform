import io
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Use isolated test DB path via env or direct engine? Let's test against app with clean temp DB or existing app.
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_flow_and_roles(client: TestClient):
    # Register new student
    email = "test_student_99@tensorlab.vn"
    r = client.post(
        "/api/auth/register",
        json={"email": email, "full_name": "Học viên Test", "password": "secret123"},
    )
    if r.status_code == 200:
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
    else:
        headers = _login(client, email, "secret123")

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["role"] == "student"

    # Student forbidden on instructor analytics
    forbidden = client.get("/api/analytics/instructor", headers=headers)
    assert forbidden.status_code == 403

    # Instructor succeeds
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")
    ok = client.get("/api/analytics/instructor", headers=inst_headers)
    assert ok.status_code == 200
    assert ok.json()["summary"]["total_courses"] >= 6
    assert ok.json()["summary"]["total_problems"] >= 26


def test_courses_lessons_and_quiz(client: TestClient):
    headers = _login(client, "hocvien@tensorlab.vn", "123456")
    courses = client.get("/api/courses", headers=headers).json()
    assert len(courses) >= 6

    detail = client.get(f"/api/courses/{courses[0]['slug']}", headers=headers).json()
    assert len(detail["lessons"]) >= 3
    assert len(detail["quizzes"]) >= 1

    # Toggle lesson complete
    les_id = detail["lessons"][0]["id"]
    t1 = client.post(f"/api/lessons/{les_id}/complete", headers=headers)
    assert t1.status_code == 200
    # Toggle back to restore state
    t2 = client.post(f"/api/lessons/{les_id}/complete", headers=headers)
    assert t2.status_code == 200

    # Submit quiz
    quiz = detail["quizzes"][0]
    answers = [0] * len(quiz["questions"])
    q_res = client.post(f"/api/quizzes/{quiz['id']}/submit", json={"answers": answers}, headers=headers)
    assert q_res.status_code == 200
    assert "score" in q_res.json()
    assert len(q_res.json()["details"]) == len(quiz["questions"])


def test_datasets_list_preview_and_download(client: TestClient):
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


def test_sandbox_security_guard(client: TestClient):
    for bad_code in [
        "import os\nprint(os.listdir('.'))",
        "f = open('secret.txt', 'w')",
        "__import__('subprocess').run(['echo', 'hi'])",
    ]:
        r = client.post("/api/playground/run", json={"code": bad_code})
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "error"
        assert "Bảo mật Sandbox" in body["stderr"]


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

        # Submit official solution
        res = client.post(
            f"/api/problems/{p['slug']}/submit",
            json={"code": sol_code},
            headers=stu_headers,
        )
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["status"] == "passed", f"{p['slug']} failed: {data['stderr']} | {data['test_results']}"
        assert data["score"] == 100.0, f"{p['slug']} score={data['score']}"

        # Submit starter code (should fail < 100)
        bad_res = client.post(
            f"/api/problems/{p['slug']}/submit",
            json={"code": detail["starter_code"]},
            headers=stu_headers,
        )
        assert bad_res.status_code == 200
        assert bad_res.json()["score"] < 100.0


def test_analytics_dashboard_and_recommendations(client: TestClient):
    headers = _login(client, "hocvien@tensorlab.vn", "123456")
    r = client.get("/api/analytics/dashboard", headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert len(body["skill_mastery"]) == 8
    assert isinstance(body["recommendations"], list)
    assert body["kpis"]["overall_level"] in ("Cơ bản", "Trung cấp", "Nâng cao")


def test_instructor_crud_course_and_dataset(client: TestClient):
    inst_headers = _login(client, "giangvien@tensorlab.vn", "123456")

    # Create & delete course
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
    del_c = client.delete(f"/api/courses/{cid}", headers=inst_headers)
    assert del_c.status_code == 200

    # Upload & delete CSV dataset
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
    del_ds = client.delete(f"/api/datasets/{ds_id}", headers=inst_headers)
    assert del_ds.status_code == 200
