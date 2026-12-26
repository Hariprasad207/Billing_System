from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies   import get_db
from app.api.dependencies import get_current_user
from app.schemas.auth import (
    CurrentUserResponse,
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    LogoutResponse,
    RefreshTokenRequest,
    TokenResponse,
)
from app.services.auth_service import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    login_user,
    logout_user,
    refresh_user_token,
)

router = APIRouter(prefix="/auth",tags=["Authentication"])

@router.post("/login",response_model= LoginResponse)
def login(
    request: LoginRequest,
    db:Session = Depends(get_db)
):
    try:
        return login_user(db=db, username= request.username, password= request.password)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=  status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

@router.post("/refresh",response_model=TokenResponse)
def refresh(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        return refresh_user_token(
            db= db, refresh_token= request.refresh_token
        )
    except InvalidRefreshTokenError:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid or expired refresh Token"
        )

@router.post("/logout", response_model= LogoutResponse)
def logout(
    request: LogoutRequest,
    db: Session = Depends(get_db)
):
    logout_user(db= db, refresh_token= request.refresh_token)
    return {"message": "Logged out successfully."}

@router.get("/me", response_model=CurrentUserResponse)
def get_me(
    current_user: CurrentUserResponse = Depends(get_current_user),
):
    return current_user
