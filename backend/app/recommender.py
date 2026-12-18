import json
from typing import Any
from sqlalchemy.orm import Session

from .models import (
    Course,
    Lesson,
    LessonProgress,
    PlacementAssessment,
    Problem,
    Quiz,
    QuizAttempt,
    Submission,
)

SKILL_DOMAINS: list[dict[str, Any]] = [
    {
        "key": "linear_algebra",
        "label": "Toán học & Xác suất",
        "prereqs": [],
    },
    {
        "key": "preprocessing",
        "label": "Tiền xử lý & Chuỗi thời gian",
        "prereqs": [],
    },
    {
        "key": "optimization",
        "label": "Tối ưu hóa & Hàm mất mát",
        "prereqs": ["linear_algebra"],
    },
    {
        "key": "supervised_ml",
        "label": "Học máy Có giám sát",
        "prereqs": ["linear_algebra", "optimization"],
    },
    {
        "key": "unsupervised_ml",
        "label": "Học không giám sát",
        "prereqs": ["linear_algebra"],
    },
    {
        "key": "evaluation",
        "label": "Đánh giá & MLOps",
        "prereqs": ["supervised_ml"],
    },
    {
        "key": "nlp_cv",
        "label": "NLP, CV & Hệ gợi ý",
        "prereqs": ["linear_algebra", "preprocessing"],
    },
    {
        "key": "deep_learning",
        "label": "Deep Learning & Kiến trúc",
        "prereqs": ["linear_algebra", "optimization", "supervised_ml"],
    },
]

DOMAIN_LABELS = {d["key"]: d["label"] for d in SKILL_DOMAINS}


def compute_skill_mastery(db: Session, user_id: int) -> tuple[list[dict[str, Any]], str]:
    problems = db.query(Problem).all()
    lessons = db.query(Lesson).all()
    quizzes = db.query(Quiz).all()

    submissions = db.query(Submission).filter(Submission.user_id == user_id).all()
    completed_lesson_ids = {
        lp.lesson_id
        for lp in db.query(LessonProgress)
        .filter(LessonProgress.user_id == user_id, LessonProgress.completed.is_(True))
        .all()
    }
    quiz_attempts = db.query(QuizAttempt).filter(QuizAttempt.user_id == user_id).all()

    best_problem_score: dict[int, float] = {}
    problem_attempts_count: dict[int, int] = {}
    for sub in submissions:
        problem_attempts_count[sub.problem_id] = problem_attempts_count.get(sub.problem_id, 0) + 1
        prev = best_problem_score.get(sub.problem_id, -1.0)
        if sub.score > prev:
            best_problem_score[sub.problem_id] = sub.score

    best_quiz_score: dict[int, float] = {}
    for qa in quiz_attempts:
        prev = best_quiz_score.get(qa.quiz_id, -1.0)
        if qa.score > prev:
            best_quiz_score[qa.quiz_id] = qa.score

    latest_placement = (
        db.query(PlacementAssessment)
        .filter(PlacementAssessment.user_id == user_id)
        .order_by(PlacementAssessment.created_at.desc())
        .first()
    )
    placement_domain_scores: dict[str, float] = {}
    if latest_placement:
        try:
            placement_domain_scores = json.loads(latest_placement.domain_scores_json or "{}")
        except Exception:
            placement_domain_scores = {}

    mastery_list: list[dict[str, Any]] = []
    for domain in SKILL_DOMAINS:
        key = domain["key"]
        dom_problems = [p for p in problems if p.skill_domain == key]
        dom_lessons = [l for l in lessons if l.skill_domain == key]
        dom_quizzes = [q for q in quizzes if q.skill_domain == key]

        # Coding component (70%)
        if dom_problems:
            p_scores = []
            solved_count = 0
            for p in dom_problems:
                raw_best = best_problem_score.get(p.id, 0.0)
                attempts = problem_attempts_count.get(p.id, 0)
                if raw_best >= 100.0:
                    solved_count += 1
                factor = max(0.85, 1.0 - 0.03 * max(0, attempts - 1)) if attempts > 0 else 1.0
                p_scores.append(raw_best * factor)
            coding_avg = sum(p_scores) / len(dom_problems)
        else:
            coding_avg = 0.0
            solved_count = 0

        # Quiz component (20%)
        if dom_quizzes:
            q_scores = [best_quiz_score.get(q.id, 0.0) for q in dom_quizzes]
            quiz_avg = sum(q_scores) / len(dom_quizzes)
        else:
            quiz_avg = coding_avg

        # Lesson completion component (10%)
        if dom_lessons:
            done_lessons = sum(1 for l in dom_lessons if l.id in completed_lesson_ids)
            lesson_pct = (done_lessons / len(dom_lessons)) * 100.0
        else:
            done_lessons = 0
            lesson_pct = coding_avg

        mastery = round(0.70 * coding_avg + 0.20 * quiz_avg + 0.10 * lesson_pct, 1)
        if mastery == 0.0 and key in placement_domain_scores:
            mastery = round(float(placement_domain_scores[key]), 1)
        mastery_list.append(
            {
                "domain": key,
                "label": domain["label"],
                "mastery": mastery,
                "solved_problems": solved_count,
                "total_problems": len(dom_problems),
                "completed_lessons": done_lessons,
                "total_lessons": len(dom_lessons),
            }
        )

    avg_mastery = sum(item["mastery"] for item in mastery_list) / max(1, len(mastery_list))
    if avg_mastery >= 70.0:
        overall_level = "Nâng cao"
    elif avg_mastery >= 35.0:
        overall_level = "Trung cấp"
    else:
        overall_level = "Cơ bản"

    return mastery_list, overall_level


def get_recommendations(db: Session, user_id: int) -> dict[str, Any]:
    skill_mastery, overall_level = compute_skill_mastery(db, user_id)
    mastery_map = {m["domain"]: m["mastery"] for m in skill_mastery}

    courses = {c.id: c for c in db.query(Course).all()}
    lessons = db.query(Lesson).order_by(Lesson.order_index).all()
    problems = db.query(Problem).order_by(Problem.order_index).all()
    quizzes = db.query(Quiz).all()

    submissions = db.query(Submission).filter(Submission.user_id == user_id).all()
    completed_lesson_ids = {
        lp.lesson_id
        for lp in db.query(LessonProgress)
        .filter(LessonProgress.user_id == user_id, LessonProgress.completed.is_(True))
        .all()
    }
    attempted_quiz_ids = {
        qa.quiz_id for qa in db.query(QuizAttempt).filter(QuizAttempt.user_id == user_id).all()
    }

    best_problem_score: dict[int, float] = {}
    for sub in submissions:
        if sub.score > best_problem_score.get(sub.problem_id, -1.0):
            best_problem_score[sub.problem_id] = sub.score

    recs: list[dict[str, Any]] = []
    seen_targets: set[str] = set()

    # 1. Remediation: Unpassed attempted problems
    for p in problems:
        if p.id in best_problem_score and best_problem_score[p.id] < 100.0:
            target_key = f"problem:{p.slug}"
            if target_key in seen_targets:
                continue
            seen_targets.add(target_key)
            # Check if there is an incomplete lesson in same domain or linked lesson
            dom_m = mastery_map.get(p.skill_domain, 0.0)
            recs.append(
                {
                    "type": "remediation_problem",
                    "priority": 100,
                    "badge": "Cần củng cố",
                    "title": p.title,
                    "domain": p.skill_domain,
                    "domain_label": DOMAIN_LABELS.get(p.skill_domain, p.skill_domain),
                    "difficulty": p.difficulty,
                    "reason": (
                        f"Bạn đã thử bài này (điểm cao nhất {best_problem_score[p.id]:.0f}/100) "
                        f"và mức thành thạo '{DOMAIN_LABELS.get(p.skill_domain, p.skill_domain)}' hiện đạt {dom_m:.0f}%. "
                        f"Hãy hoàn thiện bài tập để nâng độ vững kiến thức."
                    ),
                    "action_url": f"/problems/{p.slug}",
                    "action_label": "Làm lại bài tập",
                }
            )

    # 2. Incomplete theory lessons in weak domains (< 55%)
    weak_domains = sorted(skill_mastery, key=lambda x: x["mastery"])
    for dm in weak_domains:
        if dm["mastery"] < 55.0:
            dom_lessons = [l for l in lessons if l.skill_domain == dm["domain"] and l.id not in completed_lesson_ids]
            if dom_lessons:
                les = dom_lessons[0]
                course = courses.get(les.course_id)
                target_key = f"lesson:{les.slug}"
                if target_key not in seen_targets and course:
                    seen_targets.add(target_key)
                    recs.append(
                        {
                            "type": "theory_lesson",
                            "priority": 90 - dm["mastery"] * 0.2,
                            "badge": "Lấp lỗ hổng lý thuyết",
                            "title": les.title,
                            "domain": dm["domain"],
                            "domain_label": dm["label"],
                            "difficulty": course.level,
                            "reason": (
                                f"Chủ đề '{dm['label']}' đang ở mức {dm['mastery']:.0f}%. "
                                f"Đọc bài giảng '{les.title}' trong khóa '{course.title}' sẽ giúp bạn nắm chắc công thức trước khi lập trình."
                            ),
                            "action_url": f"/courses/{course.slug}?lesson={les.slug}",
                            "action_label": "Học bài giảng",
                        }
                    )

    # 3. Zone of Proximal Development (ZPD): unsolved problems with satisfied prerequisites
    for p in problems:
        if best_problem_score.get(p.id, 0.0) >= 100.0:
            continue
        target_key = f"problem:{p.slug}"
        if target_key in seen_targets:
            continue
        try:
            prereqs = json.loads(p.prerequisites_json or "[]")
        except Exception:
            prereqs = []
        if not prereqs:
            for sd in SKILL_DOMAINS:
                if sd["key"] == p.skill_domain:
                    prereqs = sd["prereqs"]
                    break
        prereqs_met = all(mastery_map.get(pr, 0.0) >= 45.0 for pr in prereqs)
        dom_m = mastery_map.get(p.skill_domain, 0.0)

        diff_target = 20.0 if p.difficulty == "beginner" else (45.0 if p.difficulty == "intermediate" else 70.0)
        if prereqs_met or p.difficulty == "beginner":
            seen_targets.add(target_key)
            gap_score = abs(dom_m - diff_target)
            priority = 80.0 - gap_score * 0.3 + (10.0 if prereqs_met and prereqs else 0.0)
            prereq_note = (
                "Bạn đã đạt ngưỡng kiến thức nền tảng tiên quyết. "
                if prereqs and prereqs_met
                else ""
            )
            recs.append(
                {
                    "type": "zpd_problem",
                    "priority": priority,
                    "badge": "Phù hợp năng lực" if p.difficulty != "advanced" else "Thử thách nâng cao",
                    "title": p.title,
                    "domain": p.skill_domain,
                    "domain_label": DOMAIN_LABELS.get(p.skill_domain, p.skill_domain),
                    "difficulty": p.difficulty,
                    "reason": (
                        f"{prereq_note}Mức độ '{p.difficulty}' phù hợp để nâng điểm thành thạo "
                        f"'{DOMAIN_LABELS.get(p.skill_domain, p.skill_domain)}' (hiện {dom_m:.0f}%)."
                    ),
                    "action_url": f"/problems/{p.slug}",
                    "action_label": "Giải bài tập",
                }
            )

    # 4. Unattempted quizzes
    for q in quizzes:
        if q.id not in attempted_quiz_ids:
            course = courses.get(q.course_id)
            if not course:
                continue
            target_key = f"quiz:{q.id}"
            if target_key not in seen_targets:
                seen_targets.add(target_key)
                recs.append(
                    {
                        "type": "quiz",
                        "priority": 65.0,
                        "badge": "Kiểm tra trắc nghiệm",
                        "title": q.title,
                        "domain": q.skill_domain,
                        "domain_label": DOMAIN_LABELS.get(q.skill_domain, q.skill_domain),
                        "difficulty": course.level,
                        "reason": (
                            f"Bạn chưa làm bài kiểm tra trắc nghiệm của khóa '{course.title}'. "
                            "Hoàn thành quiz giúp hệ thống đánh giá chính xác mức độ hiểu lý thuyết."
                        ),
                        "action_url": f"/courses/{course.slug}?tab=quiz",
                        "action_label": "Làm bài Quiz",
                    }
                )

    recs.sort(key=lambda r: r["priority"], reverse=True)
    return {
        "skill_mastery": skill_mastery,
        "overall_level": overall_level,
        "recommendations": recs[:5],
    }


def evaluate_recommender_vs_baseline(db: Session) -> dict[str, Any]:
    """Compare Adaptive Recommender against a deterministic Random Baseline across 3 learner profiles."""
    import random

    problems = db.query(Problem).order_by(Problem.order_index).all()
    if not problems:
        return {"profiles": [], "summary": {}}

    domain_prereqs = {d["key"]: d["prereqs"] for d in SKILL_DOMAINS}
    rng = random.Random(42)

    profiles = [
        {
            "name": "Học viên mới (Cold-start)",
            "solved_slugs": set(),
            "failed_slugs": set(),
            "mastery": {d["key"]: 0.0 for d in SKILL_DOMAINS},
        },
        {
            "name": "Học viên đang yếu phần Tối ưu & Phân loại",
            "solved_slugs": {"softmax-from-scratch", "zscore-and-minmax"},
            "failed_slugs": {"logistic-regression-scratch", "adam-optimizer-step"},
            "mastery": {
                "linear_algebra": 75.0,
                "preprocessing": 55.0,
                "optimization": 25.0,
                "supervised_ml": 20.0,
                "unsupervised_ml": 0.0,
                "evaluation": 0.0,
                "nlp_cv": 0.0,
                "deep_learning": 0.0,
            },
        },
        {
            "name": "Học viên Khá (Chuẩn bị vào Deep Learning)",
            "solved_slugs": {
                "softmax-from-scratch",
                "gradient-descent-1d",
                "linear-regression-normal-eq",
                "logistic-regression-scratch",
                "knn-iris-classifier",
                "zscore-and-minmax",
                "kfold-stratified-split",
            },
            "failed_slugs": set(),
            "mastery": {
                "linear_algebra": 90.0,
                "preprocessing": 80.0,
                "optimization": 78.0,
                "supervised_ml": 85.0,
                "unsupervised_ml": 40.0,
                "evaluation": 50.0,
                "nlp_cv": 20.0,
                "deep_learning": 15.0,
            },
        },
    ]

    def _is_prereq_met(prob: Problem, mastery_map: dict[str, float]) -> bool:
        try:
            prereqs = json.loads(prob.prerequisites_json or "[]")
        except Exception:
            prereqs = []
        if not prereqs:
            prereqs = domain_prereqs.get(prob.skill_domain, [])
        return all(mastery_map.get(pr, 0.0) >= 45.0 for pr in prereqs)

    def _is_relevant(prob: Problem, prof: dict[str, Any]) -> bool:
        if prob.slug in prof["solved_slugs"]:
            return False
        if prob.slug in prof["failed_slugs"]:
            return True
        if not prof["solved_slugs"]:
            return prob.difficulty == "beginner"
        return _is_prereq_met(prob, prof["mastery"])

    profile_reports = []
    ad_p5_all, ad_prereq_all, ad_leak_all = [], [], []
    rd_p5_all, rd_prereq_all, rd_leak_all = [], [], []

    for prof in profiles:
        # Adaptive Top-5 ranking
        scored = []
        for p in problems:
            if p.slug in prof["solved_slugs"]:
                continue
            if p.slug in prof["failed_slugs"]:
                prio = 100.0
            elif _is_prereq_met(p, prof["mastery"]) or p.difficulty == "beginner":
                dom_m = prof["mastery"].get(p.skill_domain, 0.0)
                diff_target = 20.0 if p.difficulty == "beginner" else (45.0 if p.difficulty == "intermediate" else 70.0)
                prio = 80.0 - abs(dom_m - diff_target) * 0.3
            else:
                continue
            scored.append((prio, p))
        scored.sort(key=lambda x: x[0], reverse=True)
        adaptive_top5 = [p for _, p in scored[:5]]

        # Random Top-5 baseline across all problems
        random_top5 = rng.sample(problems, min(5, len(problems)))

        def _metrics_for(picks: list[Problem]) -> tuple[float, float, float]:
            if not picks:
                return 0.0, 0.0, 0.0
            rel = sum(1 for p in picks if _is_relevant(p, prof)) / len(picks)
            pre = sum(1 for p in picks if _is_prereq_met(p, prof["mastery"]) or p.difficulty == "beginner") / len(picks)
            leak = sum(1 for p in picks if p.slug in prof["solved_slugs"]) / len(picks)
            return round(rel * 100, 1), round(pre * 100, 1), round(leak * 100, 1)

        ad_p5, ad_pre, ad_leak = _metrics_for(adaptive_top5)
        rd_p5, rd_pre, rd_leak = _metrics_for(random_top5)

        ad_p5_all.append(ad_p5)
        ad_prereq_all.append(ad_pre)
        ad_leak_all.append(ad_leak)
        rd_p5_all.append(rd_p5)
        rd_prereq_all.append(rd_pre)
        rd_leak_all.append(rd_leak)

        profile_reports.append(
            {
                "profile": prof["name"],
                "adaptive": {
                    "precision_at_5": ad_p5,
                    "prereq_compliance": ad_pre,
                    "solved_leak_rate": ad_leak,
                },
                "random_baseline": {
                    "precision_at_5": rd_p5,
                    "prereq_compliance": rd_pre,
                    "solved_leak_rate": rd_leak,
                },
            }
        )

    n = len(profiles)
    return {
        "summary": {
            "adaptive_precision_at_5": round(sum(ad_p5_all) / n, 1),
            "random_precision_at_5": round(sum(rd_p5_all) / n, 1),
            "adaptive_prereq_compliance": round(sum(ad_prereq_all) / n, 1),
            "random_prereq_compliance": round(sum(rd_prereq_all) / n, 1),
            "adaptive_solved_leak_rate": round(sum(ad_leak_all) / n, 1),
            "random_solved_leak_rate": round(sum(rd_leak_all) / n, 1),
        },
        "profiles": profile_reports,
    }
