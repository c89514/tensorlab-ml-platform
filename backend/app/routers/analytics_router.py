import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import get_current_user, require_instructor
from ..database import get_db
from ..models import (
    Course,
    CourseEnrollment,
    Lesson,
    LessonProgress,
    PlacementAssessment,
    Problem,
    QuizAttempt,
    Submission,
    User,
)
from ..recommender import DOMAIN_LABELS, evaluate_recommender_vs_baseline, get_recommendations

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/recommendations")
def get_adaptive_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_recommendations(db, current_user.id)


@router.get("/dashboard")
def get_student_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rec_bundle = get_recommendations(db, current_user.id)

    total_problems = db.query(Problem).count()
    total_lessons = db.query(Lesson).count()
    completed_lessons = (
        db.query(LessonProgress)
        .filter(LessonProgress.user_id == current_user.id, LessonProgress.completed.is_(True))
        .count()
    )

    submissions = (
        db.query(Submission)
        .filter(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.asc())
        .all()
    )
    solved_problem_ids = {s.problem_id for s in submissions if s.status == "passed"}
    avg_score = round(sum(s.score for s in submissions) / len(submissions), 1) if submissions else 0.0

    # Score trend (last 12 submissions)
    score_trend = [
        {
            "index": idx + 1,
            "problem": s.problem.title[:22] + ("..." if len(s.problem.title) > 22 else ""),
            "score": s.score,
            "status": s.status,
            "date": s.created_at.strftime("%d/%m"),
        }
        for idx, s in enumerate(submissions[-12:])
    ]

    # Course progress
    completed_lesson_ids = {
        lp.lesson_id
        for lp in db.query(LessonProgress)
        .filter(LessonProgress.user_id == current_user.id, LessonProgress.completed.is_(True))
        .all()
    }
    courses = db.query(Course).order_by(Course.order_index).all()
    course_progress = []
    for c in courses:
        tot = len(c.lessons)
        done = sum(1 for l in c.lessons if l.id in completed_lesson_ids)
        course_progress.append(
            {
                "slug": c.slug,
                "title": c.title,
                "level": c.level,
                "completed_lessons": done,
                "total_lessons": tot,
                "progress_pct": round((done / tot) * 100, 1) if tot else 0.0,
            }
        )

    recent_submissions = [
        {
            "id": s.id,
            "problem_slug": s.problem.slug,
            "problem_title": s.problem.title,
            "status": s.status,
            "score": s.score,
            "passed_tests": s.passed_tests,
            "total_tests": s.total_tests,
            "runtime_ms": s.runtime_ms,
            "created_at": s.created_at.isoformat(),
        }
        for s in reversed(submissions[-8:])
    ]

    quiz_attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == current_user.id).count()

    latest_placement = (
        db.query(PlacementAssessment)
        .filter(PlacementAssessment.user_id == current_user.id)
        .order_by(PlacementAssessment.created_at.desc())
        .first()
    )
    placement_summary = None
    if latest_placement:
        rec_slugs = json.loads(latest_placement.recommended_courses_json or "[]")
        courses_by_slug = {c.slug: c for c in courses}
        enrolled_ids = {
            e.course_id
            for e in db.query(CourseEnrollment).filter(CourseEnrollment.user_id == current_user.id).all()
        }
        placement_summary = {
            "determined_level": latest_placement.determined_level,
            "score_pct": latest_placement.score_pct,
            "recommended_courses": [
                {
                    "id": courses_by_slug[s].id,
                    "slug": courses_by_slug[s].slug,
                    "title": courses_by_slug[s].title,
                    "level": courses_by_slug[s].level,
                    "enrolled": courses_by_slug[s].id in enrolled_ids,
                }
                for s in rec_slugs
                if s in courses_by_slug
            ],
        }

    return {
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "role": current_user.role,
            "xp": current_user.xp,
            "streak_days": current_user.streak_days,
            "onboarding_completed": current_user.onboarding_completed,
            "placement_level": current_user.placement_level,
        },
        "placement_assessment": placement_summary,
        "kpis": {
            "xp": current_user.xp,
            "streak_days": current_user.streak_days,
            "solved_problems": len(solved_problem_ids),
            "total_problems": total_problems,
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
            "total_submissions": len(submissions),
            "avg_score": avg_score,
            "quiz_attempts": quiz_attempts,
            "overall_level": rec_bundle["overall_level"],
        },
        "skill_mastery": rec_bundle["skill_mastery"],
        "recommendations": rec_bundle["recommendations"],
        "score_trend": score_trend,
        "course_progress": course_progress,
        "recent_submissions": recent_submissions,
    }


@router.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    students = db.query(User).filter(User.role == "student").all()
    subs = db.query(Submission).all()
    board = []
    for st in students:
        st_subs = [s for s in subs if s.user_id == st.id]
        solved = len({s.problem_id for s in st_subs if s.status == "passed"})
        avg_score = round(sum(s.score for s in st_subs) / len(st_subs), 1) if st_subs else 0.0
        board.append(
            {
                "user_id": st.id,
                "full_name": st.full_name,
                "xp": st.xp,
                "streak_days": st.streak_days,
                "solved_problems": solved,
                "avg_score": avg_score,
            }
        )
    board.sort(key=lambda r: (-r["xp"], -r["solved_problems"], -r["avg_score"]))
    for idx, item in enumerate(board, start=1):
        item["rank"] = idx
    return board[:20]


@router.get("/recommender-eval")
def get_recommender_evaluation(
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    return evaluate_recommender_vs_baseline(db)


@router.get("/instructor")
def get_instructor_analytics(
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    students = db.query(User).filter(User.role == "student").all()
    courses = db.query(Course).all()
    problems = db.query(Problem).order_by(Problem.order_index).all()
    submissions = db.query(Submission).order_by(Submission.created_at.desc()).all()

    problem_stats = []
    for p in problems:
        p_subs = [s for s in submissions if s.problem_id == p.id]
        passed = sum(1 for s in p_subs if s.status == "passed")
        pass_rate = round((passed / len(p_subs)) * 100, 1) if p_subs else 0.0
        avg_s = round(sum(s.score for s in p_subs) / len(p_subs), 1) if p_subs else 0.0
        problem_stats.append(
            {
                "id": p.id,
                "slug": p.slug,
                "title": p.title,
                "difficulty": p.difficulty,
                "domain_label": DOMAIN_LABELS.get(p.skill_domain, p.skill_domain),
                "submissions_count": len(p_subs),
                "pass_rate": pass_rate,
                "avg_score": avg_s,
            }
        )

    recent_subs = [
        {
            "id": s.id,
            "student_name": s.user.full_name,
            "student_email": s.user.email,
            "problem_title": s.problem.title,
            "problem_slug": s.problem.slug,
            "status": s.status,
            "score": s.score,
            "runtime_ms": s.runtime_ms,
            "created_at": s.created_at.isoformat(),
        }
        for s in submissions[:15]
    ]

    at_risk_students = []
    for st in students:
        st_subs = [s for s in submissions if s.user_id == st.id]
        solved_cnt = len({s.problem_id for s in st_subs if s.status == "passed"})
        avg_st = round(sum(s.score for s in st_subs) / len(st_subs), 1) if st_subs else 0.0
        if solved_cnt < 2 or (st_subs and avg_st < 65.0):
            at_risk_students.append(
                {
                    "id": st.id,
                    "full_name": st.full_name,
                    "email": st.email,
                    "xp": st.xp,
                    "solved_problems": solved_cnt,
                    "submissions_count": len(st_subs),
                    "avg_score": avg_st,
                }
            )

    return {
        "summary": {
            "total_students": len(students),
            "total_courses": len(courses),
            "total_problems": len(problems),
            "total_submissions": len(submissions),
            "overall_pass_rate": round(
                (sum(1 for s in submissions if s.status == "passed") / len(submissions)) * 100, 1
            )
            if submissions
            else 0.0,
        },
        "problem_stats": problem_stats,
        "recent_submissions": recent_subs,
        "at_risk_students": at_risk_students,
        "recommender_eval": evaluate_recommender_vs_baseline(db),
    }
