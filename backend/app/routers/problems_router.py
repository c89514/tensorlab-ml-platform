import json
import threading
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..auth import get_current_user, get_optional_user, require_instructor
from ..database import get_db
from ..models import Dataset, Problem, Submission, User
from ..sandbox import execute_python_code
from ..schemas import (
    CodeExecuteRequest,
    ExecutionResultOut,
    PlaygroundRunRequest,
    ProblemCreate,
    ProblemUpdate,
)

router = APIRouter(prefix="/api", tags=["Problems & Sandbox"])
_inflight_lock = threading.Lock()
_inflight_submissions: set[tuple[int, int]] = set()


def _dataset_map(db: Session) -> dict[str, str]:
    return {d.slug: d.filename for d in db.query(Dataset).all()}


@router.get("/problems")
def list_problems(
    difficulty: Optional[str] = Query(default=None),
    skill_domain: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    query = db.query(Problem).order_by(Problem.order_index, Problem.id)
    if difficulty and difficulty != "all":
        query = query.filter(Problem.difficulty == difficulty)
    if skill_domain and skill_domain != "all":
        query = query.filter(Problem.skill_domain == skill_domain)
    problems = query.all()

    if search:
        s = search.strip().lower()
        problems = [
            p
            for p in problems
            if s in p.title.lower() or s in p.category.lower() or s in p.description_md.lower()
        ]

    best_scores: dict[int, float] = {}
    attempts_count: dict[int, int] = {}
    if current_user:
        subs = db.query(Submission).filter(Submission.user_id == current_user.id).all()
        for sub in subs:
            attempts_count[sub.problem_id] = attempts_count.get(sub.problem_id, 0) + 1
            if sub.score > best_scores.get(sub.problem_id, -1.0):
                best_scores[sub.problem_id] = sub.score

    return [
        {
            "id": p.id,
            "slug": p.slug,
            "title": p.title,
            "difficulty": p.difficulty,
            "category": p.category,
            "skill_domain": p.skill_domain,
            "course_id": p.course_id,
            "dataset_slug": p.dataset.slug if p.dataset else None,
            "dataset_name": p.dataset.name if p.dataset else None,
            "xp_reward": p.xp_reward,
            "best_score": best_scores.get(p.id),
            "attempts": attempts_count.get(p.id, 0),
            "solved": best_scores.get(p.id, 0.0) >= 100.0,
        }
        for p in problems
    ]


@router.get("/problems/{slug}")
def get_problem_detail(
    slug: str,
    include_solution: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    prob = db.query(Problem).filter(Problem.slug == slug).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    all_tests = json.loads(prob.test_cases_json or "[]")
    public_tests = [
        {"name": t["name"], "code": t["code"], "weight": t.get("weight", 25)}
        for t in all_tests
        if not t.get("is_hidden", False)
    ]
    hidden_count = sum(1 for t in all_tests if t.get("is_hidden", False))

    submissions_out = []
    if current_user:
        subs = (
            db.query(Submission)
            .filter(Submission.user_id == current_user.id, Submission.problem_id == prob.id)
            .order_by(Submission.created_at.desc())
            .limit(10)
            .all()
        )
        submissions_out = [
            {
                "id": s.id,
                "status": s.status,
                "score": s.score,
                "passed_tests": s.passed_tests,
                "total_tests": s.total_tests,
                "runtime_ms": s.runtime_ms,
                "code": s.code,
                "created_at": s.created_at.isoformat(),
            }
            for s in subs
        ]

    expose_solution = include_solution or (current_user is not None and current_user.role == "instructor")

    return {
        "id": prob.id,
        "slug": prob.slug,
        "title": prob.title,
        "difficulty": prob.difficulty,
        "category": prob.category,
        "skill_domain": prob.skill_domain,
        "course_id": prob.course_id,
        "course_slug": prob.course.slug if prob.course else None,
        "course_title": prob.course.title if prob.course else None,
        "dataset": {
            "slug": prob.dataset.slug,
            "name": prob.dataset.name,
            "row_count": prob.dataset.row_count,
            "col_count": prob.dataset.col_count,
            "target_column": prob.dataset.target_column,
        }
        if prob.dataset
        else None,
        "prerequisites": json.loads(prob.prerequisites_json or "[]"),
        "description_md": prob.description_md,
        "starter_code": prob.starter_code,
        "solution_code": prob.solution_code if expose_solution else None,
        "hints": json.loads(prob.hints_json or "[]"),
        "public_tests": public_tests,
        "hidden_tests_count": hidden_count,
        "total_tests_count": len(all_tests),
        "xp_reward": prob.xp_reward,
        "submissions": submissions_out,
    }


@router.post("/problems/{slug}/run", response_model=ExecutionResultOut)
def run_problem_code(
    slug: str,
    payload: CodeExecuteRequest,
    db: Session = Depends(get_db),
):
    prob = db.query(Problem).filter(Problem.slug == slug).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")
    dataset_slug = prob.dataset.slug if prob.dataset else None
    result = execute_python_code(
        code=payload.code,
        test_cases=None,
        dataset_slug=dataset_slug,
        dataset_map=_dataset_map(db),
    )
    return ExecutionResultOut(**result)


@router.post("/problems/{slug}/submit", response_model=ExecutionResultOut)
def submit_problem_code(
    slug: str,
    payload: CodeExecuteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    prob = db.query(Problem).filter(Problem.slug == slug).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

    key = (current_user.id, prob.id)
    with _inflight_lock:
        if key in _inflight_submissions:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Bài nộp trước đó đang được chấm, vui lòng chờ giây lát.",
            )
        _inflight_submissions.add(key)

    try:
        test_cases = json.loads(prob.test_cases_json or "[]")
        dataset_slug = prob.dataset.slug if prob.dataset else None

        had_passed_before = (
            db.query(Submission)
            .filter(
                Submission.user_id == current_user.id,
                Submission.problem_id == prob.id,
                Submission.status == "passed",
            )
            .first()
            is not None
        )

        result = execute_python_code(
            code=payload.code,
            test_cases=test_cases,
            dataset_slug=dataset_slug,
            dataset_map=_dataset_map(db),
        )

        sub = Submission(
            user_id=current_user.id,
            problem_id=prob.id,
            code=payload.code,
            status=result["status"],
            score=float(result["score"]),
            passed_tests=int(result["passed_tests"]),
            total_tests=int(result["total_tests"]),
            runtime_ms=int(result["runtime_ms"]),
            stdout=result["stdout"],
            stderr=result["stderr"],
            test_results_json=json.dumps(result["test_results"], ensure_ascii=False),
            metrics_json=json.dumps(result["metrics"], ensure_ascii=False),
            plots_json=json.dumps(result["plots"]),
        )
        db.add(sub)

        xp_earned = 0
        if result["status"] == "passed" and not had_passed_before:
            xp_earned = prob.xp_reward
            current_user.xp += xp_earned
        db.commit()
        db.refresh(sub)

        return ExecutionResultOut(**result, submission_id=sub.id, xp_earned=xp_earned)
    finally:
        with _inflight_lock:
            _inflight_submissions.discard(key)


@router.post("/playground/run", response_model=ExecutionResultOut)
def run_playground(
    payload: PlaygroundRunRequest,
    db: Session = Depends(get_db),
):
    result = execute_python_code(
        code=payload.code,
        test_cases=None,
        dataset_slug=payload.dataset_slug,
        dataset_map=_dataset_map(db),
    )
    return ExecutionResultOut(**result)


@router.post("/problems", status_code=status.HTTP_201_CREATED)
def create_problem(
    payload: ProblemCreate,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    if db.query(Problem).filter(Problem.slug == payload.slug).first():
        raise HTTPException(status_code=400, detail="Slug bài tập đã tồn tại.")
    prob = Problem(
        slug=payload.slug,
        title=payload.title,
        difficulty=payload.difficulty,
        category=payload.category,
        skill_domain=payload.skill_domain,
        course_id=payload.course_id,
        lesson_id=payload.lesson_id,
        dataset_id=payload.dataset_id,
        prerequisites_json=json.dumps(payload.prerequisites),
        description_md=payload.description_md,
        starter_code=payload.starter_code,
        solution_code=payload.solution_code,
        hints_json=json.dumps(payload.hints, ensure_ascii=False),
        test_cases_json=json.dumps([t.model_dump() for t in payload.test_cases], ensure_ascii=False),
        xp_reward=payload.xp_reward,
        order_index=payload.order_index,
    )
    db.add(prob)
    db.commit()
    db.refresh(prob)
    return {"id": prob.id, "slug": prob.slug, "title": prob.title}


@router.put("/problems/{problem_id}")
def update_problem(
    problem_id: int,
    payload: ProblemUpdate,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    prob = db.query(Problem).filter(Problem.id == problem_id).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")
    data = payload.model_dump(exclude_unset=True)
    if "hints" in data:
        prob.hints_json = json.dumps(data.pop("hints"), ensure_ascii=False)
    if "test_cases" in data:
        prob.test_cases_json = json.dumps(
            [t if isinstance(t, dict) else t.model_dump() for t in data.pop("test_cases")],
            ensure_ascii=False,
        )
    for k, v in data.items():
        setattr(prob, k, v)
    db.commit()
    db.refresh(prob)
    return {"id": prob.id, "slug": prob.slug, "title": prob.title}


@router.delete("/problems/{problem_id}")
def delete_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    prob = db.query(Problem).filter(Problem.id == problem_id).first()
    if not prob:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")
    db.delete(prob)
    db.commit()
    return {"message": "Đã xóa bài tập."}
