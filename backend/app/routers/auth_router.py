import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)
from ..database import get_db
from ..models import PasswordResetToken, User
from ..schemas import (
    AdminCreateUserRequest,
    AdminRoleUpdateRequest,
    AuthResponse,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserOut,
)

router = APIRouter(prefix="/api", tags=["Auth & Admin"])


@router.post("/auth/register", response_model=AuthResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email này đã được đăng ký.",
        )
    # Public self-registration strictly creates 'student' accounts;
    # instructor/admin accounts are provisioned only by Admin.
    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="student",
        xp=0,
        streak_days=1,
        onboarding_completed=False,
        placement_level="",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id, user.email, user.role)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/auth/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác.",
        )
    token = create_access_token(user.id, user.email, user.role)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/auth/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.put("/auth/profile", response_model=UserOut)
def update_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    current_user.full_name = payload.full_name.strip()
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.post("/auth/change-password")
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Mật khẩu hiện tại không chính xác.")
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"message": "Đổi mật khẩu thành công."}


@router.post("/auth/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {
            "message": "Nếu email tồn tại trên hệ thống, mã khôi phục đã được tạo.",
            "reset_token": None,
        }
    token = secrets.token_urlsafe(24)
    reset_rec = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
        used=False,
    )
    db.add(reset_rec)
    db.commit()
    return {
        "message": "Mã khôi phục mật khẩu có hiệu lực trong 15 phút.",
        "reset_token": token,
    }


@router.post("/auth/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    rec = db.query(PasswordResetToken).filter(PasswordResetToken.token == payload.token.strip()).first()
    if not rec or rec.used:
        raise HTTPException(status_code=400, detail="Mã khôi phục không hợp lệ hoặc đã được sử dụng.")
    exp = rec.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Mã khôi phục đã hết hạn.")
    user = db.query(User).filter(User.id == rec.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Tài khoản không tồn tại.")
    user.password_hash = hash_password(payload.new_password)
    rec.used = True
    db.commit()
    return {"message": "Khôi phục mật khẩu thành công. Bạn có thể đăng nhập bằng mật khẩu mới."}


# ---------- Admin User Management ----------
@router.get("/admin/users")
def list_users_admin(
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    users = db.query(User).order_by(User.id.asc()).all()
    return [UserOut.model_validate(u) for u in users]


@router.post("/admin/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user_admin(
    payload: AdminCreateUserRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký.")
    if payload.role not in ("student", "instructor", "admin"):
        raise HTTPException(status_code=400, detail="Vai trò không hợp lệ.")
    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        xp=0,
        streak_days=1,
        onboarding_completed=(payload.role != "student"),
        placement_level="",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.patch("/admin/users/{user_id}/role", response_model=UserOut)
def update_user_role_admin(
    user_id: int,
    payload: AdminRoleUpdateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if payload.role not in ("student", "instructor", "admin"):
        raise HTTPException(status_code=400, detail="Vai trò không hợp lệ.")
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng.")
    if target.id == admin.id and payload.role != "admin":
        raise HTTPException(status_code=400, detail="Không thể tự hạ quyền quản trị viên của chính mình.")
    target.role = payload.role
    db.commit()
    db.refresh(target)
    return UserOut.model_validate(target)


@router.delete("/admin/users/{user_id}")
def delete_user_admin(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Không thể tự xóa tài khoản quản trị viên đang đăng nhập.")
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng.")
    db.delete(target)
    db.commit()
    return {"message": "Đã xóa tài khoản người dùng."}
