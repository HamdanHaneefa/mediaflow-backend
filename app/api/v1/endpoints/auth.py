from datetime import timedelta
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, settings
from app.api.deps import get_current_user, get_current_active_admin, log_activity
from app.models.crm import User, ActivityLog
from app.schemas.crm import UserResponse, UserCreate, Token, ActivityLogResponse, UserPasswordUpdate, UserProfileUpdate

router = APIRouter()

@router.post("/login", response_model=Token)
def login_access_token(
    db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    log_activity(db, user.id, "USER_LOGIN", "User", str(user.id), {"email": user.email})

    return {
        "access_token": create_access_token(
            user.email, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.get("/me", response_model=UserResponse)
def read_users_me(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get current user.
    """
    return current_user

@router.put("/me", response_model=UserResponse)
def update_user_me(
    *,
    db: Session = Depends(get_db),
    profile_in: UserProfileUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update current user profile.
    """
    update_data = profile_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(current_user, key, value)
        
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    
    log_activity(db, current_user.id, "UPDATED_PROFILE", "User", str(current_user.id), update_data)
    return current_user

@router.post("/users", response_model=UserResponse)
def create_user(
    *,
    db: Session = Depends(get_db),
    user_in: UserCreate,
    current_user: User = Depends(get_current_active_admin)
) -> Any:
    """
    Create new user. Only admins can do this.
    """
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        system_role=user_in.system_role,
        job_title=user_in.job_title,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    log_activity(db, current_user.id, "CREATED_USER", "User", str(user.id), {"email": user.email, "role": user.system_role, "job_title": user.job_title})

    return user

@router.get("/users", response_model=List[UserResponse])
def read_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_admin)
) -> Any:
    """
    Retrieve users. Admin only.
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/activity", response_model=List[ActivityLogResponse])
def read_activity_logs(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_admin)
) -> Any:
    """
    Retrieve activity logs. Admin only.
    """
    logs = db.query(ActivityLog).order_by(desc(ActivityLog.timestamp)).offset(skip).limit(limit).all()
    return logs

@router.put("/password")
def update_password(
    *,
    db: Session = Depends(get_db),
    password_in: UserPasswordUpdate,
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update password for current user.
    """
    if not verify_password(password_in.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect current password")
    
    current_user.hashed_password = get_password_hash(password_in.new_password)
    db.add(current_user)
    db.commit()
    
    log_activity(db, current_user.id, "UPDATED_PASSWORD", "User", str(current_user.id), {})
    return {"message": "Password updated successfully"}
