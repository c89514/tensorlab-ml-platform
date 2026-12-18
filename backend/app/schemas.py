from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


# ---------- Auth ----------
class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=4, max_length=128)
    role: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    xp: int
    streak_days: int
    onboarding_completed: bool = False
    placement_level: str = ""
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileUpdateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=4, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=6, max_length=128)


class AdminRoleUpdateRequest(BaseModel):
    role: str


class AdminCreateUserRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="instructor")


class PlacementSubmitRequest(BaseModel):
    background: str
    learning_goal: str
    answers: list[int]
    auto_enroll: bool = False


# ---------- Courses & Lessons ----------
class LessonCreate(BaseModel):
    slug: str
    title: str
    content_md: str
    code_example: str = ""
    video_url: str = ""
    video_title: str = ""
    duration_minutes: int = 20
    order_index: int = 1
    skill_domain: str = "linear_algebra"


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    content_md: Optional[str] = None
    code_example: Optional[str] = None
    video_url: Optional[str] = None
    video_title: Optional[str] = None
    duration_minutes: Optional[int] = None
    order_index: Optional[int] = None
    skill_domain: Optional[str] = None


class CourseCreate(BaseModel):
    slug: str
    title: str
    description: str
    level: str = "beginner"
    category: str = "Học máy"
    skill_domain: str = "linear_algebra"
    thumbnail_color: str = "from-cyan-500 to-blue-600"
    estimated_hours: int = 6
    order_index: int = 10


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    level: Optional[str] = None
    category: Optional[str] = None
    skill_domain: Optional[str] = None
    estimated_hours: Optional[int] = None
    order_index: Optional[int] = None


class QuizSubmitRequest(BaseModel):
    answers: list[int]


# ---------- Problems & Sandbox ----------
class TestCaseSchema(BaseModel):
    name: str
    code: str
    is_hidden: bool = False
    weight: float = 25.0


class ProblemCreate(BaseModel):
    slug: str
    title: str
    difficulty: str = "beginner"
    category: str = "Thuật toán ML"
    skill_domain: str = "supervised_ml"
    course_id: Optional[int] = None
    lesson_id: Optional[int] = None
    dataset_id: Optional[int] = None
    prerequisites: list[str] = Field(default_factory=list)
    description_md: str
    starter_code: str
    solution_code: str = ""
    hints: list[str] = Field(default_factory=list)
    test_cases: list[TestCaseSchema] = Field(default_factory=list)
    xp_reward: int = 50
    order_index: int = 99


class ProblemUpdate(BaseModel):
    title: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    skill_domain: Optional[str] = None
    course_id: Optional[int] = None
    dataset_id: Optional[int] = None
    description_md: Optional[str] = None
    starter_code: Optional[str] = None
    solution_code: Optional[str] = None
    hints: Optional[list[str]] = None
    test_cases: Optional[list[TestCaseSchema]] = None
    xp_reward: Optional[int] = None


class CodeExecuteRequest(BaseModel):
    code: str


class PlaygroundRunRequest(BaseModel):
    code: str
    dataset_slug: Optional[str] = None


class ExecutionResultOut(BaseModel):
    status: str
    score: float = 0.0
    passed_tests: int = 0
    total_tests: int = 0
    runtime_ms: int = 0
    stdout: str = ""
    stderr: str = ""
    test_results: list[dict[str, Any]] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    plots: list[str] = Field(default_factory=list)
    submission_id: Optional[int] = None
    xp_earned: int = 0
