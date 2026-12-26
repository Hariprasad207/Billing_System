from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.permission import require_permission
from app.db.dependencies import get_db
from app.schemas.user import (
    CreateManagerRequest,
    ResetUserPasswordRequest,
    UpdateUserRequest,
    UpdateUserStatusRequest,
    UserResponse,
)
from app.services.user_service import (
    ManagerRoleNotFoundError,
    ProtectedOwnerError,
    UserNotFoundError,
    UsernameAlreadyExistError,
    create_manager,
    get_user,
    list_users,
    reset_user_password,
    update_user,
    update_user_status,
)

router = APIRouter(prefix="/users", tags=["User Management"])

@router.get("",response_model=list[UserResponse])
def get_all_users(db:Session = Depends(get_db),
_: None = Depends(require_permission("user:manage"))):
    return list_users(db)

@router.post("",response_model=UserResponse,status_code=status.HTTP_201_CREATED,)
def create_manager_account(
    request: CreateManagerRequest,
    db: Session = Depends(get_db),
    _: None = Depends(require_permission("user:manage")),
):
    try:
        return create_manager(
            db=db,
            username=request.username,
            full_name=request.full_name,
            password=request.password,
        )

    except UsernameAlreadyExistError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists.",
        )

    except ManagerRoleNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Manager role is not configured.",
        )

@router.get("/{user_id}",response_model=UserResponse,)
def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(require_permission("user:manage")),
):
    try:
        return get_user(
            db=db,
            user_id=user_id,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

@router.patch("/{user_id}",response_model=UserResponse,)
def update_user_details(
    user_id: int,
    request: UpdateUserRequest,
    db: Session = Depends(get_db),
    _: None = Depends(require_permission("user:manage")),
):
    try:
        return update_user(
            db=db,
            user_id=user_id,
            full_name=request.full_name,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

@router.patch("/{user_id}/status",response_model=UserResponse,)
def change_user_status(
    user_id: int,
    request: UpdateUserStatusRequest,
    db: Session = Depends(get_db),
    _: None = Depends(require_permission("user:manage")),
):
    try:
        return update_user_status(
            db=db,
            user_id=user_id,
            is_active=request.is_active,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    except ProtectedOwnerError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        )

@router.post("/{user_id}/reset-password",response_model=UserResponse,)
def change_user_password(
    user_id: int,
    request: ResetUserPasswordRequest,
    db: Session = Depends(get_db),
    _: None = Depends(require_permission("user:manage")),
):
    try:
        return reset_user_password(
            db=db,
            user_id=user_id,
            new_password=request.new_password,
        )

    except UserNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    except ProtectedOwnerError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        )
