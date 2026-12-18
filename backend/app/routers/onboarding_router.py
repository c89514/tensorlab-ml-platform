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
    {
        "id": "none",
        "label": "Tôi có ít hoặc chưa có kiến thức về Học máy (nên học tuần tự từ Khóa 1)",
    },
    {
        "id": "python_basic",
        "label": "Tôi có một số kiến thức cơ bản về Python/ML và muốn hệ thống lại đầy đủ hơn",
    },
    {
        "id": "ml_experience",
        "label": "Tôi đã có kinh nghiệm thực tế xử lý dữ liệu & xây dựng mô hình, muốn học nâng cao",
    },
]

GOAL_OPTIONS = [
    {
        "id": "foundations",
        "label": "Học bài bản từ nền tảng (Toán, NumPy, Hồi quy, Phân loại, Phân cụm)",
    },
    {
        "id": "data_science_mlops",
        "label": "Tập trung thực chiến Khoa học Dữ liệu, Chuỗi thời gian & MLOps",
    },
    {
        "id": "deep_learning_papers",
        "label": "Khám phá chuyên sâu Deep Learning, Thị giác Máy tính (CV) & NLP",
    },
]

# General prerequisite & readiness self-assessment modeled on Google ML Crash Course
PLACEMENT_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "p1",
        "domain": "preprocessing",
        "topic_label": "Lập trình Python cơ bản",
        "question": "Mức độ thành thạo lập trình Python cơ bản của bạn hiện tại?",
        "helper_text": "Biến, hàm, vòng lặp for, câu điều kiện if/else, list, dict và định dạng chuỗi.",
        "options": [
            "Chưa từng lập trình Python hoặc mới bắt đầu",
            "Đã biết cú pháp cơ bản nhưng ít viết code",
            "Khá quen thuộc, tự viết được hàm và xử lý dữ liệu cơ bản",
            "Thành thạo Python (bao gồm list comprehension, cấu trúc dữ liệu)",
        ],
        "prework_title": "Thực hành làm quen cú pháp Python ngay trên Playground",
        "prework_url": "/playground",
    },
    {
        "id": "p2",
        "domain": "linear_algebra",
        "topic_label": "Thư viện NumPy & Pandas",
        "question": "Bạn đã quen làm việc với mảng NumPy và bảng dữ liệu Pandas (CSV) chưa?",
        "helper_text": "Tạo mảng đa chiều, thao tác cột/hàng, đọc và xem thống kê bảng dữ liệu.",
        "options": [
            "Chưa dùng NumPy hay Pandas bao giờ",
            "Biết khái niệm sơ bộ, cần xem hướng dẫn khi viết",
            "Biết đọc CSV bằng Pandas và tính toán cơ bản với NumPy",
            "Sử dụng thành thạo NumPy vector hóa và xử lý bảng Pandas",
        ],
        "prework_title": "Ôn nhanh Bài 1.2: Vector, Ma trận & Broadcasting trong NumPy",
        "prework_url": "/courses/math-and-optimization-ml?lesson=vector-matrix-broadcasting",
    },
    {
        "id": "p3",
        "domain": "linear_algebra",
        "topic_label": "Đại số & Đại số tuyến tính",
        "question": "Bạn cảm thấy thế nào với Đại số cơ bản (phương trình đường thẳng, logarit) và Ma trận/Vector?",
        "helper_text": "Phương trình tuyến tính y = wx + b, hàm log/sigmoid, cộng và nhân ma trận.",
        "options": [
            "Lâu rồi không dùng hoặc thấy khá khó tiếp cận",
            "Nhớ đại số phổ thông nhưng chưa rõ về vector/ma trận",
            "Hiểu phương trình tuyến tính và phép nhân ma trận cơ bản",
            "Tự tin với Đại số tuyến tính, tensor và biểu diễn ma trận",
        ],
        "prework_title": "Bắt đầu từ Bài 1.1 & Bài 1.2 (có video trực quan)",
        "prework_url": "/courses/math-and-optimization-ml?lesson=ml-zero-to-hero-roadmap",
    },
    {
        "id": "p4",
        "domain": "evaluation",
        "topic_label": "Thống kê & Đọc biểu đồ",
        "question": "Bạn có tự tin với Thống kê cơ bản và khả năng đọc biểu đồ dữ liệu không?",
        "helper_text": "Giá trị trung bình (mean), trung vị (median), độ lệch chuẩn, ngoại lai và biểu đồ phân phối.",
        "options": [
            "Chưa nắm rõ các chỉ số thống kê và cách đọc biểu đồ",
            "Biết trung bình/trung vị nhưng ít phân tích phân phối dữ liệu",
            "Hiểu độ lệch chuẩn, ngoại lai và đọc tốt biểu đồ thống kê",
            "Thành thạo phân tích thống kê và trực quan hóa dữ liệu",
        ],
        "prework_title": "Khám phá trực quan 5 bộ dữ liệu mẫu tại Kho Dữ liệu",
        "prework_url": "/datasets",
    },
    {
        "id": "p5",
        "domain": "optimization",
        "topic_label": "Giải tích & Tư duy tối ưu (Không bắt buộc)",
        "question": "Mức độ quen thuộc của bạn với khái niệm Đạo hàm và độ dốc (Gradient)?",
        "helper_text": "Không cần tự giải tích phức tạp, chỉ cần hiểu trực giác độ dốc và chiều tối ưu hóa.",
        "options": [
            "Chưa rõ hoặc đã quên kiến thức về đạo hàm",
            "Nhớ khái niệm đạo hàm là độ dốc nhưng chưa biết ứng dụng vào ML",
            "Hiểu đạo hàm riêng và ý tưởng đi xuống dốc Gradient Descent",
            "Hiểu rõ đạo hàm riêng, quy tắc chuỗi (Chain Rule) và tối ưu hóa",
        ],
        "prework_title": "Xem Video gốc TensorLab ở Bài 1.3: Đạo hàm & Gradient Descent",
        "prework_url": "/courses/math-and-optimization-ml?lesson=gradient-descent-intuition",
    },
    {
        "id": "p6",
        "domain": "supervised_ml",
        "topic_label": "Kinh nghiệm mô hình Học máy & Deep Learning",
        "question": "Bạn đã từng thử huấn luyện mô hình Học máy hoặc Mạng Nơ-ron trước đây chưa?",
        "helper_text": "Hồi quy tuyến tính, phân loại, chia tập Train/Test, đánh giá mô hình hoặc mạng nơ-ron.",
        "options": [
            "Chưa từng làm mô hình Học máy nào",
            "Đã xem qua lý thuyết hoặc chạy thử vài ví dụ nhỏ",
            "Đã tự huấn luyện được mô hình cơ bản với Scikit-learn",
            "Đã có kinh nghiệm thực chiến cả ML cổ điển lẫn Deep Learning",
        ],
        "prework_title": "Đi tuần tự từ Khóa 1 -> Khóa 2 để xây nền tảng chắc chắn",
        "prework_url": "/courses/math-and-optimization-ml",
    },
]

RATING_BASELINES = {0: 8.0, 1: 20.0, 2: 38.0, 3: 55.0}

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

    weak_set = set(weak_domains)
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

        if c.skill_domain in weak_set:
            score += 35.0
            reasons.append("giúp bổ sung kiến thức nền bạn muốn củng cố thêm")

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
            "topic_label": q["topic_label"],
            "question": q["question"],
            "helper_text": q["helper_text"],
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
                        "reason": f"Đề xuất từ khảo sát đầu vào (trình độ {LEVEL_LABELS.get(latest.determined_level, latest.determined_level)}).",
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
        "assessment_mode": "self_assessment",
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
        raise HTTPException(status_code=400, detail="Vui lòng chọn đầy đủ tất cả 6 mục khảo sát.")
    for ans in payload.answers:
        if not isinstance(ans, int) or ans < 0 or ans > 3:
            raise HTTPException(status_code=400, detail="Giá trị mức độ tự đánh giá phải nằm trong khoảng 0 đến 3.")

    readiness_score = sum(payload.answers)
    max_score = len(PLACEMENT_QUESTIONS) * 3
    score_pct = round((readiness_score / max_score) * 100.0, 1)

    if score_pct >= 75.0 and payload.background != "none":
        determined_level = "advanced"
    elif score_pct >= 40.0 or (payload.background == "ml_experience" and score_pct >= 25.0):
        determined_level = "intermediate"
    else:
        determined_level = "beginner"

    domain_buckets: dict[str, list[float]] = {}
    weak_domains: list[str] = []
    details: list[dict[str, Any]] = []
    prework_tips: list[dict[str, Any]] = []

    for idx, q in enumerate(PLACEMENT_QUESTIONS):
        rating = payload.answers[idx]
        baseline = RATING_BASELINES[rating]
        domain_buckets.setdefault(q["domain"], []).append(baseline)
        is_ready = rating >= 2
        if not is_ready and q["domain"] not in weak_domains:
            weak_domains.append(q["domain"])

        advice = (
            "Bạn đã đủ nền tảng cho chủ đề này, có thể vào thẳng bài học và bài tập."
            if is_ready
            else q["prework_title"]
        )
        details.append(
            {
                "id": q["id"],
                "topic_label": q["topic_label"],
                "selected_index": rating,
                "selected_label": q["options"][rating],
                "status": "ready" if is_ready else "need_prework",
                "advice": advice,
                "action_url": q["prework_url"],
            }
        )
        if not is_ready:
            prework_tips.append(
                {
                    "id": q["id"],
                    "topic_label": q["topic_label"],
                    "rating": rating,
                    "status": "need_prework",
                    "recommendation": q["prework_title"],
                    "action_url": q["prework_url"],
                }
            )

    domain_scores: dict[str, float] = {
        dom: round(sum(vals) / len(vals), 1) for dom, vals in domain_buckets.items()
    }
    if "supervised_ml" in domain_scores:
        sup_val = domain_scores["supervised_ml"]
        domain_scores.setdefault("unsupervised_ml", round(sup_val * 0.85, 1))
        domain_scores.setdefault("deep_learning", round(sup_val * 0.75, 1))
        domain_scores.setdefault("nlp_cv", round(sup_val * 0.75, 1))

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
    if determined_level == "beginner":
        summary = (
            f"Mức độ sẵn sàng đầu vào của bạn là {score_pct}% (Cơ bản). "
            "Bạn nên đi tuần tự từ Khóa 1 và kết hợp xem các video minh họa để xây nền vững chắc."
        )
    elif determined_level == "intermediate":
        summary = (
            f"Mức độ sẵn sàng đầu vào của bạn là {score_pct}% (Trung cấp). "
            "Bạn đã có nền tảng khá tốt, có thể ôn nhanh các mục còn yếu rồi chọn học thẳng các khóa trọng tâm bên dưới."
        )
    else:
        summary = (
            f"Mức độ sẵn sàng đầu vào của bạn là {score_pct}% (Nâng cao). "
            "Bạn đã sẵn sàng khám phá ngay các khóa học chuyên sâu về Deep Learning, CV/NLP và MLOps."
        )

    return {
        "score_pct": score_pct,
        "readiness_score": readiness_score,
        "max_score": max_score,
        "determined_level": determined_level,
        "level_label": level_label,
        "summary": summary,
        "details": details,
        "prework_tips": prework_tips,
        "recommended_courses": recommended_courses,
        "user": UserOut.model_validate(current_user),
    }
