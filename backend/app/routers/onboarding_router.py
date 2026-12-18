import json
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..models import Course, CourseEnrollment, PlacementAssessment, User
from ..schemas import PlacementSubmitRequest, UserOut

router = APIRouter(prefix="/api/onboarding", tags=["Onboarding"])

BACKGROUND_OPTIONS = [
    {"id": "none", "label": "Mới bắt đầu (Chưa có nền tảng Python hoặc ML)"},
    {"id": "python_basic", "label": "Biết Python & Toán cơ bản (Chưa làm nhiều mô hình ML)"},
    {"id": "ml_experience", "label": "Đã từng huấn luyện mô hình ML (Muốn học sâu bản chất & Deep Learning)"},
]

GOAL_OPTIONS = [
    {"id": "foundations", "label": "Xây nền tảng vững từ Toán, NumPy đến Học máy cổ điển"},
    {"id": "data_science_mlops", "label": "Thực chiến Khoa học Dữ liệu, Chuỗi thời gian & MLOps"},
    {"id": "deep_learning_papers", "label": "Chinh phục Deep Learning, NLP/CV & Kiến trúc Bài báo (Transformer, DDPM, ViT)"},
]

PLACEMENT_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "p1",
        "domain": "linear_algebra",
        "question": "Cho ma trận X có shape (120, 8) và vector trọng số w có shape (8,). Kết quả phép nhân X @ w có shape là gì?",
        "options": ["(8, 120)", "(120,)", "(120, 8)", "(8,)"],
        "correct_index": 1,
        "explanation": "Nhân ma trận (120, 8) với vector (8,) cho ra vector 1 chiều có 120 phần tử.",
    },
    {
        "id": "p2",
        "domain": "preprocessing",
        "question": "Hành động nào gây ra lỗi rò rỉ dữ liệu (Data Leakage) trong quy trình chuẩn bị dữ liệu?",
        "options": [
            "Gọi StandardScaler().fit_transform(X) trên toàn bộ dữ liệu trước khi chia train/test",
            "Đặt StandardScaler() vào bên trong sklearn.pipeline.Pipeline",
            "Dùng random_state cố định khi chia tập train/test",
            "Tính giá trị trung bình chỉ trên tập train rồi áp dụng transform lên tập test",
        ],
        "correct_index": 0,
        "explanation": "Fit scaler trên toàn bộ tập dữ liệu làm thông tin mean/std của tập test rò rỉ vào quá trình huấn luyện.",
    },
    {
        "id": "p3",
        "domain": "optimization",
        "question": "Vì sao cần trừ đi max(z) trước khi tính exp(z) trong hàm Softmax?",
        "options": [
            "Để giảm số chiều của vector đầu ra",
            "Để tránh tràn số dấu phẩy động (overflow -> NaN) mà giữ nguyên phân phối xác suất",
            "Để ép mọi xác suất đầu ra bằng 0.5",
            "Để loại bỏ nhu cầu tính tổng ở mẫu số",
        ],
        "correct_index": 1,
        "explanation": "Trừ max(z) giúp số mũ lớn nhất bằng 0 (e^0 = 1), đảm bảo không tràn số float64.",
    },
    {
        "id": "p4",
        "domain": "supervised_ml",
        "question": "Trong dữ liệu mất cân bằng lớp nghiêm trọng (ví dụ 98% lớp 0, 2% lớp 1), chỉ số nào phản ánh đúng chất lượng mô hình hơn Accuracy?",
        "options": [
            "Mean Squared Error (MSE)",
            "F1-Score hoặc ROC-AUC",
            "Tổng số epoch huấn luyện",
            "Hệ số R-squared",
        ],
        "correct_index": 1,
        "explanation": "Accuracy dễ gây hiểu nhầm khi dữ liệu lệch; F1-Score và ROC-AUC phản ánh khả năng phát hiện đúng lớp thiểu số.",
    },
    {
        "id": "p5",
        "domain": "evaluation",
        "question": "Chỉ số PSI (Population Stability Index) >= 0.25 trong giám sát mô hình Production báo hiệu điều gì?",
        "options": [
            "Phân phối dữ liệu ổn định hoàn toàn",
            "Có sự dịch chuyển phân phối dữ liệu đầu vào (Data Drift) đáng kể, cần kiểm tra hoặc tái huấn luyện",
            "Mô hình đã đạt 100% độ chính xác",
            "Tốc độ suy luận (latency) quá nhanh",
        ],
        "correct_index": 1,
        "explanation": "PSI >= 0.25 là ngưỡng cảnh báo Data Drift nghiêm trọng giữa dữ liệu thực tế và dữ liệu huấn luyện.",
    },
    {
        "id": "p6",
        "domain": "deep_learning",
        "question": "Trong cơ chế Scaled Dot-Product Attention, vì sao tích vô hướng QK^T được chia cho sqrt(d_k)?",
        "options": [
            "Để giảm số lượng tham số mô hình đi một nửa",
            "Để giữ phương sai của attention scores ổn định, tránh đẩy Softmax vào vùng bão hòa gradient",
            "Để chuyển vector thành ma trận đường chéo",
            "Để bỏ qua hoàn toàn các token đứng trước",
        ],
        "correct_index": 1,
        "explanation": "Khi d_k lớn, tích vô hướng có phương sai lớn khiến Softmax bão hòa và gradient gần bằng 0.",
    },
]

LEVEL_LABELS = {
    "beginner": "Cơ bản",
    "intermediate": "Trung cấp",
    "advanced": "Nâng cao",
}


def _select_recommended_courses(
    db: Session,
    determined_level: str,
    learning_goal: str,
    weak_domains: list[str],
    enrolled_ids: set[int],
) -> list[dict[str, Any]]:
    courses = db.query(Course).order_by(Course.order_index).all()
    if not courses:
        return []

    goal_domains = {
        "foundations": {"linear_algebra", "supervised_ml", "unsupervised_ml"},
        "data_science_mlops": {"preprocessing", "supervised_ml", "evaluation"},
        "deep_learning_papers": {"deep_learning", "nlp_cv", "optimization"},
    }.get(learning_goal, set())

    scored_courses = []
    for c in courses:
        score = 0.0
        reasons = []
        if c.level == determined_level:
            score += 40.0
            reasons.append(f"phù hợp trình độ {LEVEL_LABELS.get(determined_level, determined_level)}")
        elif determined_level == "beginner" and c.level == "intermediate":
            score += 15.0
        elif determined_level == "advanced" and c.level == "intermediate":
            score += 20.0

        if c.skill_domain in weak_domains:
            score += 35.0
            reasons.append("củng cố mảng kiến thức bạn trả lời chưa chắc ở bài đánh giá đầu vào")

        if c.skill_domain in goal_domains:
            score += 25.0
            reasons.append("khớp trực tiếp với mục tiêu học tập đã chọn")

        if not reasons:
            reasons.append("giúp hoàn thiện lộ trình kiến thức Học máy có hệ thống")

        scored_courses.append(
            (
                score,
                {
                    "id": c.id,
                    "slug": c.slug,
                    "title": c.title,
                    "level": c.level,
                    "level_label": LEVEL_LABELS.get(c.level, c.level),
                    "estimated_hours": c.estimated_hours,
                    "total_lessons": len(c.lessons),
                    "total_problems": len(c.problems),
                    "enrolled": c.id in enrolled_ids,
                    "reason": "Khóa học này " + ", ".join(reasons) + ".",
                },
            )
        )

    scored_courses.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored_courses[:3]]


@router.get("/assessment")
def get_placement_assessment(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    safe_questions = [
        {
            "id": q["id"],
            "domain": q["domain"],
            "question": q["question"],
            "options": q["options"],
        }
        for q in PLACEMENT_QUESTIONS
    ]

    latest = (
        db.query(PlacementAssessment)
        .filter(PlacementAssessment.user_id == current_user.id)
        .order_by(PlacementAssessment.created_at.desc())
        .first()
    )
    enrolled_ids = {
        e.course_id
        for e in db.query(CourseEnrollment).filter(CourseEnrollment.user_id == current_user.id).all()
    }

    last_result = None
    if latest:
        rec_slugs = json.loads(latest.recommended_courses_json or "[]")
        courses_by_slug = {c.slug: c for c in db.query(Course).all()}
        rec_courses = []
        for slug in rec_slugs:
            c = courses_by_slug.get(slug)
            if c:
                rec_courses.append(
                    {
                        "id": c.id,
                        "slug": c.slug,
                        "title": c.title,
                        "level": c.level,
                        "level_label": LEVEL_LABELS.get(c.level, c.level),
                        "estimated_hours": c.estimated_hours,
                        "total_lessons": len(c.lessons),
                        "total_problems": len(c.problems),
                        "enrolled": c.id in enrolled_ids,
                        "reason": f"Đề xuất từ bài đánh giá đầu vào (trình độ {LEVEL_LABELS.get(latest.determined_level, latest.determined_level)}).",
                    }
                )
        last_result = {
            "score_pct": latest.score_pct,
            "determined_level": latest.determined_level,
            "level_label": LEVEL_LABELS.get(latest.determined_level, latest.determined_level),
            "background": latest.background,
            "learning_goal": latest.learning_goal,
            "recommended_courses": rec_courses,
        }

    return {
        "background_options": BACKGROUND_OPTIONS,
        "goal_options": GOAL_OPTIONS,
        "questions": safe_questions,
        "last_result": last_result,
    }


@router.post("/assessment")
def submit_placement_assessment(
    payload: PlacementSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if len(payload.answers) != len(PLACEMENT_QUESTIONS):
        raise HTTPException(status_code=400, detail="Vui lòng trả lời đầy đủ tất cả 6 câu hỏi đánh giá.")

    correct_count = 0
    details = []
    domain_scores: dict[str, float] = {}
    weak_domains: list[str] = []

    for idx, q in enumerate(PLACEMENT_QUESTIONS):
        selected = payload.answers[idx]
        is_correct = selected == q["correct_index"]
        if is_correct:
            correct_count += 1
            domain_scores[q["domain"]] = 45.0
        else:
            domain_scores[q["domain"]] = 10.0
            weak_domains.append(q["domain"])
        details.append(
            {
                "id": q["id"],
                "selected_index": selected,
                "correct_index": q["correct_index"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total = len(PLACEMENT_QUESTIONS)
    score_pct = round((correct_count / total) * 100.0, 1)

    if score_pct >= 80.0 and payload.background != "none":
        determined_level = "advanced"
    elif score_pct >= 45.0 or (payload.background == "ml_experience" and score_pct >= 30.0):
        determined_level = "intermediate"
    else:
        determined_level = "beginner"

    enrolled_ids = {
        e.course_id
        for e in db.query(CourseEnrollment).filter(CourseEnrollment.user_id == current_user.id).all()
    }
    recommended_courses = _select_recommended_courses(
        db=db,
        determined_level=determined_level,
        learning_goal=payload.learning_goal,
        weak_domains=weak_domains,
        enrolled_ids=enrolled_ids,
    )

    if payload.auto_enroll:
        for rc in recommended_courses:
            if rc["id"] not in enrolled_ids:
                db.add(CourseEnrollment(user_id=current_user.id, course_id=rc["id"]))
                rc["enrolled"] = True

    assessment = PlacementAssessment(
        user_id=current_user.id,
        background=payload.background,
        learning_goal=payload.learning_goal,
        score_pct=score_pct,
        determined_level=determined_level,
        domain_scores_json=json.dumps(domain_scores),
        recommended_courses_json=json.dumps([rc["slug"] for rc in recommended_courses]),
    )
    db.add(assessment)
    current_user.onboarding_completed = True
    current_user.placement_level = determined_level
    db.commit()
    db.refresh(current_user)

    level_label = LEVEL_LABELS.get(determined_level, determined_level)
    summary = (
        f"Bạn trả lời đúng {correct_count}/{total} câu ({score_pct}%). "
        f"Hệ thống xếp loại trình độ đầu vào của bạn ở mức {level_label} và đề xuất {len(recommended_courses)} khóa học trọng tâm."
    )

    return {
        "score_pct": score_pct,
        "correct_count": correct_count,
        "total_count": total,
        "determined_level": determined_level,
        "level_label": level_label,
        "summary": summary,
        "details": details,
        "recommended_courses": recommended_courses,
        "user": UserOut.model_validate(current_user),
    }
