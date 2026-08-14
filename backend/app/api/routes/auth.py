from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.schemas.auth import (
    CurrentUserResponse,
    LogoutRequest,
    RefreshTokenRequest,
    TokenPairResponse,
    UserLogin,
    UserRegister,
)
from app.services.auth_service import (
    login_user_service,
    logout_user_service,
    refresh_access_token_service,
    register_user_service,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=CurrentUserResponse)
def register_user(user: UserRegister, db: Session = Depends(get_db)):
    return register_user_service(db, user)


@router.post("/login", response_model=TokenPairResponse)
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    return login_user_service(db, credentials)


@router.post("/refresh", response_model=TokenPairResponse)
def refresh_access_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    return refresh_access_token_service(db, payload)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(payload: LogoutRequest, db: Session = Depends(get_db)):
    logout_user_service(db, payload)
    return None


@router.get("/me", response_model=CurrentUserResponse)
def get_current_user_profile(current_user=Depends(get_current_user)):
    return current_user
