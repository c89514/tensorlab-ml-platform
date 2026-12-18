import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..auth import get_current_user, get_optional_user, require_instructor
from ..config import MAX_VIDEO_UPLOAD_BYTES, VIDEOS_DIR
from ..database import get_db
from ..models import (
    Course,
    CourseEnrollment,
    Lesson,
    LessonProgress,
    Problem,
    Quiz,
    QuizAttempt,
    Submission,
    User,
)
from ..schemas import (
    CourseCreate,
    CourseUpdate,
    LessonCreate,
    LessonUpdate,
    QuizSubmitRequest,
)

router = APIRouter(prefix="/api", tags=["Courses"])


@router.get("/courses")
def list_courses(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    courses = db.query(Course).order_by(Course.order_index, Course.id).all()
    completed_ids: set[int] = set()
    passed_problem_ids: set[int] = set()
    enrolled_course_ids: set[int] = set()
    if current_user:
        completed_ids = {
            lp.lesson_id
            for lp in db.query(LessonProgress)
            .filter(LessonProgress.user_id == current_user.id, LessonProgress.completed.is_(True))
            .all()
        }
        passed_problem_ids = {
            s.problem_id
            for s in db.query(Submission)
            .filter(Submission.user_id == current_user.id, Submission.status == "passed")
            .all()
        }
        enrolled_course_ids = {
            e.course_id
            for e in db.query(CourseEnrollment)
            .filter(CourseEnrollment.user_id == current_user.id)
            .all()
        }

    result = []
    for c in courses:
        total_lessons = len(c.lessons)
        done_lessons = sum(1 for l in c.lessons if l.id in completed_ids)
        total_problems = len(c.problems)
        solved_problems = sum(1 for p in c.problems if p.id in passed_problem_ids)
        lesson_minutes = sum(l.duration_minutes for l in c.lessons)
        total_minutes = lesson_minutes + total_problems * 15 + len(c.quizzes) * 10
        estimated_hours = max(1, round(total_minutes / 60))
        result.append(
            {
                "id": c.id,
                "slug": c.slug,
                "title": c.title,
                "description": c.description,
                "level": c.level,
                "category": c.category,
                "skill_domain": c.skill_domain,
                "thumbnail_color": c.thumbnail_color,
                "estimated_hours": estimated_hours,
                "lesson_minutes": lesson_minutes,
                "total_minutes": total_minutes,
                "order_index": c.order_index,
                "total_lessons": total_lessons,
                "completed_lessons": done_lessons,
                "total_problems": total_problems,
                "solved_problems": solved_problems,
                "enrolled": c.id in enrolled_course_ids,
                "progress_pct": round((done_lessons / total_lessons) * 100, 1) if total_lessons else 0.0,
            }
        )
    return result


@router.get("/courses/{slug}")
def get_course_detail(
    slug: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    course = db.query(Course).filter(Course.slug == slug).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học.")

    completed_ids: set[int] = set()
    best_problem_scores: dict[int, float] = {}
    quiz_attempts_map: dict[int, QuizAttempt] = {}
    is_enrolled = False
    if current_user:
        is_enrolled = (
            db.query(CourseEnrollment)
            .filter(CourseEnrollment.user_id == current_user.id, CourseEnrollment.course_id == course.id)
            .first()
            is not None
        )
        completed_ids = {
            lp.lesson_id
            for lp in db.query(LessonProgress)
            .filter(LessonProgress.user_id == current_user.id, LessonProgress.completed.is_(True))
            .all()
        }
        for s in db.query(Submission).filter(Submission.user_id == current_user.id).all():
            if s.score > best_problem_scores.get(s.problem_id, -1.0):
                best_problem_scores[s.problem_id] = s.score
        for qa in (
            db.query(QuizAttempt)
            .filter(QuizAttempt.user_id == current_user.id)
            .order_by(QuizAttempt.created_at.desc())
            .all()
        ):
            if qa.quiz_id not in quiz_attempts_map:
                quiz_attempts_map[qa.quiz_id] = qa

    lessons_out = [
        {
            "id": l.id,
            "slug": l.slug,
            "title": l.title,
            "content_md": l.content_md,
            "code_example": l.code_example,
            "video_url": l.video_url or "",
            "video_title": l.video_title or "",
            "duration_minutes": l.duration_minutes,
            "order_index": l.order_index,
            "skill_domain": l.skill_domain,
            "completed": l.id in completed_ids,
        }
        for l in sorted(course.lessons, key=lambda x: (x.order_index, x.id))
    ]

    problems_out = [
        {
            "id": p.id,
            "slug": p.slug,
            "title": p.title,
            "difficulty": p.difficulty,
            "category": p.category,
            "skill_domain": p.skill_domain,
            "lesson_id": p.lesson_id,
            "xp_reward": p.xp_reward,
            "best_score": best_problem_scores.get(p.id),
            "solved": best_problem_scores.get(p.id, 0.0) >= 100.0,
        }
        for p in sorted(course.problems, key=lambda x: (x.order_index, x.id))
    ]

    quizzes_out = []
    for q in course.quizzes:
        questions = json.loads(q.questions_json or "[]")
        # Strip correct_index/explanation until submitted unless instructor
        safe_questions = []
        for item in questions:
            safe_q = {
                "id": item["id"],
                "question": item["question"],
                "options": item["options"],
            }
            if current_user and current_user.role in ("instructor", "admin"):
                safe_q["correct_index"] = item["correct_index"]
                safe_q["explanation"] = item.get("explanation", "")
            safe_questions.append(safe_q)
        last_attempt = quiz_attempts_map.get(q.id)
        quizzes_out.append(
            {
                "id": q.id,
                "title": q.title,
                "skill_domain": q.skill_domain,
                "questions": safe_questions,
                "last_attempt": {
                    "score": last_attempt.score,
                    "correct_count": last_attempt.correct_count,
                    "total_count": last_attempt.total_count,
                }
                if last_attempt
                else None,
            }
        )

    lesson_minutes = sum(l.duration_minutes for l in course.lessons)
    total_minutes = lesson_minutes + len(course.problems) * 15 + len(quizzes_out) * 10
    estimated_hours = max(1, round(total_minutes / 60))

    return {
        "id": course.id,
        "slug": course.slug,
        "title": course.title,
        "description": course.description,
        "level": course.level,
        "category": course.category,
        "skill_domain": course.skill_domain,
        "thumbnail_color": course.thumbnail_color,
        "estimated_hours": estimated_hours,
        "lesson_minutes": lesson_minutes,
        "total_minutes": total_minutes,
        "enrolled": is_enrolled,
        "lessons": lessons_out,
        "problems": problems_out,
        "quizzes": quizzes_out,
    }


@router.post("/courses/{course_id}/enroll")
def toggle_course_enrollment(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học.")
    existing = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.user_id == current_user.id, CourseEnrollment.course_id == course_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"course_id": course_id, "enrolled": False}
    db.add(CourseEnrollment(user_id=current_user.id, course_id=course_id))
    db.commit()
    return {"course_id": course_id, "enrolled": True}


@router.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(
    payload: CourseCreate,
    db: Session = Depends(get_db),
    instructor: User = Depends(require_instructor),
):
    if db.query(Course).filter(Course.slug == payload.slug).first():
        raise HTTPException(status_code=400, detail="Slug khóa học đã tồn tại.")
    course = Course(**payload.model_dump(), created_by=instructor.id)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.put("/courses/{course_id}")
def update_course(
    course_id: int,
    payload: CourseUpdate,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(course, k, v)
    db.commit()
    db.refresh(course)
    return course


@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học.")
    db.delete(course)
    db.commit()
    return {"message": "Đã xóa khóa học."}


@router.post("/courses/{course_id}/lessons", status_code=status.HTTP_201_CREATED)
def create_lesson(
    course_id: int,
    payload: LessonCreate,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy khóa học.")
    if db.query(Lesson).filter(Lesson.slug == payload.slug).first():
        raise HTTPException(status_code=400, detail="Slug bài giảng đã tồn tại.")
    lesson = Lesson(course_id=course_id, **payload.model_dump())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.put("/lessons/{lesson_id}")
def update_lesson(
    lesson_id: int,
    payload: LessonUpdate,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(lesson, k, v)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}")
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    _instructor: User = Depends(require_instructor),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng.")
    db.delete(lesson)
    db.commit()
    return {"message": "Đã xóa bài giảng."}


_VIDEO_MIME_TYPES = {
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".ogg": "video/ogg",
}


@router.get("/videos/{filename}")
def stream_lesson_video(filename: str):
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Tên tệp video không hợp lệ.")
    ext = Path(filename).suffix.lower()
    if ext not in _VIDEO_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Định dạng video không được hỗ trợ.")
    target = VIDEOS_DIR / filename
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Không tìm thấy video bài giảng.")
    return FileResponse(target, media_type=_VIDEO_MIME_TYPES[ext])


@router.post("/videos/upload", status_code=status.HTTP_201_CREATED)
async def upload_lesson_video(
    file: UploadFile = File(...),
    _instructor: User = Depends(require_instructor),
):
    orig_name = Path(file.filename or "lesson.mp4").name
    ext = Path(orig_name).suffix.lower()
    if ext not in {".mp4", ".webm"}:
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ tải lên tệp video .mp4 hoặc .webm.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Tệp video rỗng.")
    if len(content) > MAX_VIDEO_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Dung lượng video tối đa 50MB.")
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", Path(orig_name).stem).strip("-").lower() or "lesson"
    safe_name = f"{stem[:48]}_{secrets.token_hex(4)}{ext}"
    (VIDEOS_DIR / safe_name).write_bytes(content)
    return {
        "video_url": f"/api/videos/{safe_name}",
        "filename": safe_name,
        "size_bytes": len(content),
    }


@router.post("/lessons/{lesson_id}/complete")
def toggle_lesson_complete(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài giảng.")
    record = (
        db.query(LessonProgress)
        .filter(LessonProgress.user_id == current_user.id, LessonProgress.lesson_id == lesson_id)
        .first()
    )
    xp_earned = 0
    if record:
        record.completed = not record.completed
        record.completed_at = datetime.now(timezone.utc)
        completed = record.completed
    else:
        record = LessonProgress(user_id=current_user.id, lesson_id=lesson_id, completed=True)
        db.add(record)
        completed = True
        xp_earned = 15
        current_user.xp += xp_earned
    db.commit()
    return {"lesson_id": lesson_id, "completed": completed, "xp_earned": xp_earned, "total_xp": current_user.xp}


@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz(
    quiz_id: int,
    payload: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài kiểm tra.")
    questions = json.loads(quiz.questions_json or "[]")
    if len(payload.answers) != len(questions):
        raise HTTPException(status_code=400, detail="Vui lòng trả lời đầy đủ tất cả câu hỏi.")

    prev_best = (
        db.query(QuizAttempt)
        .filter(QuizAttempt.user_id == current_user.id, QuizAttempt.quiz_id == quiz_id)
        .all()
    )
    had_passed_before = any(a.score >= 70.0 for a in prev_best)

    correct_count = 0
    details = []
    for idx, q in enumerate(questions):
        selected = payload.answers[idx]
        correct_idx = q["correct_index"]
        is_correct = selected == correct_idx
        if is_correct:
            correct_count += 1
        details.append(
            {
                "id": q["id"],
                "selected_index": selected,
                "correct_index": correct_idx,
                "is_correct": is_correct,
                "explanation": q.get("explanation", ""),
            }
        )

    total = len(questions)
    score = round((correct_count / total) * 100.0, 1) if total else 0.0
    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz_id,
        answers_json=json.dumps(payload.answers),
        score=score,
        correct_count=correct_count,
        total_count=total,
    )
    db.add(attempt)

    xp_earned = 0
    if score >= 70.0 and not had_passed_before:
        xp_earned = 30
        current_user.xp += xp_earned
    db.commit()

    return {
        "quiz_id": quiz_id,
        "score": score,
        "correct_count": correct_count,
        "total_count": total,
        "xp_earned": xp_earned,
        "details": details,
    }
