
from fastapi import Depends, HTTPException, status
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models import Permission, RolePermission, UserRole
from app.schemas.auth import CurrentUserResponse


def require_permission(permission_code: str):
    permission_code = permission_code.strip() if permission_code else ""

    if not permission_code:
        raise ValueError("Permission code cannot be empty.")

    def permission_checker(
        current_user: CurrentUserResponse = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> None:

        permission_exists = db.scalar(
            select(
                exists().where(
                    UserRole.user_id == current_user.id,
                    UserRole.role_id == RolePermission.role_id,
                    RolePermission.permission_id == Permission.id,
                    Permission.code == permission_code,
                )
            )
        )

        if not permission_exists:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission required: {permission_code}",
            )

    return permission_checker
