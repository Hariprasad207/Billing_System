
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Role, SystemOwner, User, UserRole
from app.services.auth_service import revoke_all_refresh_tokens


# -------------------------------------------------------------------
# Custom exceptions
# -------------------------------------------------------------------

class UserNotFoundError(Exception):
    pass


class UsernameAlreadyExistError(Exception):
    pass


class ProtectedOwnerError(Exception):
    pass


class ManagerRoleNotFoundError(Exception):
    pass


# -------------------------------------------------------------------
# Internal helper
# -------------------------------------------------------------------

def _get_user_response(db: Session, user: User) -> dict:
    roles = db.scalars(
        select(Role.name)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user.id)
        .order_by(Role.name)
    ).all()

    return {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "is_active": user.is_active,
        "roles": list(roles),
        "created_at": user.created_at,
        "last_login_at": user.last_login_at,
    }


# -------------------------------------------------------------------
# List all users
# -------------------------------------------------------------------

def list_users(db: Session) -> list[dict]:
    users = db.scalars(
        select(User).order_by(User.id)
    ).all()

    return [
        _get_user_response(db, user)
        for user in users
    ]


# -------------------------------------------------------------------
# Get a user by ID
# -------------------------------------------------------------------

def get_user(db: Session, user_id: int) -> dict:
    user = db.get(User, user_id)

    if user is None:
        raise UserNotFoundError("User not found.")

    return _get_user_response(db, user)


# -------------------------------------------------------------------
# Create a Manager account
# -------------------------------------------------------------------

def create_manager(
    db: Session,
    username: str,
    full_name: str,
    password: str,
) -> dict:

    normalized_username = username.strip().lower()
    normalized_full_name = full_name.strip()

    # Check whether username already exists
    existing_user = db.scalar(
        select(User.id).where(
            func.lower(User.username) == normalized_username
        )
    )

    if existing_user is not None:
        raise UsernameAlreadyExistError(
            "Username already exists."
        )

    # Find the Manager role
    manager_role = db.scalar(
        select(Role).where(Role.name == "MANAGER")
    )

    if manager_role is None:
        raise ManagerRoleNotFoundError(
            "Manager role is not configured."
        )

    # Create Manager user
    user = User(
        username=normalized_username,
        full_name=normalized_full_name,
        password_hash=hash_password(password),
        is_active=True,
        failed_login_attempts=0,
        password_changed_at=datetime.now(timezone.utc),
    )

    try:
        db.add(user)
        db.flush()

        db.add(
            UserRole(
                user_id=user.id,
                role_id=manager_role.id,
            )
        )

        db.commit()

    except IntegrityError as exc:
        db.rollback()

        raise UsernameAlreadyExistError(
            "Username already exists or violates a uniqueness constraint."
        ) from exc

    except Exception:
        db.rollback()
        raise

    db.refresh(user)

    return _get_user_response(db, user)


# -------------------------------------------------------------------
# Update user full name
# -------------------------------------------------------------------

def update_user(
    db: Session,
    user_id: int,
    full_name: str,
) -> dict:

    user = db.get(User, user_id)

    if user is None:
        raise UserNotFoundError("User not found.")

    user.full_name = full_name.strip()

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(user)

    return _get_user_response(db, user)


# -------------------------------------------------------------------
# Activate or deactivate a user
# -------------------------------------------------------------------

def update_user_status(
    db: Session,
    user_id: int,
    is_active: bool,
) -> dict:

    user = db.scalar(
        select(User)
        .where(User.id == user_id)
        .with_for_update()
    )

    if user is None:
        raise UserNotFoundError("User not found.")

    # Protect the System Owner account
    system_owner = db.get(SystemOwner, 1)

    if (
        system_owner is not None
        and system_owner.user_id == user.id
        and not is_active
    ):
        raise ProtectedOwnerError(
            "The system Owner account cannot be deactivated."
        )

    try:
        # Revoke refresh tokens when deactivating
        if user.is_active and not is_active:
            revoke_all_refresh_tokens(db, user.id)

        user.is_active = is_active

        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(user)

    return _get_user_response(db, user)


# -------------------------------------------------------------------
# Reset a Manager's password
# -------------------------------------------------------------------

def reset_user_password(
    db: Session,
    user_id: int,
    new_password: str,
) -> dict:

    user = db.scalar(
        select(User)
        .where(User.id == user_id)
        .with_for_update()
    )

    if user is None:
        raise UserNotFoundError("User not found.")

    # Protect the System Owner account
    system_owner = db.get(SystemOwner, 1)

    if (
        system_owner is not None
        and system_owner.user_id == user.id
    ):
        raise ProtectedOwnerError(
            "The system Owner password cannot be reset through User Management."
        )

    try:
        now = datetime.now(timezone.utc)

        # Update password
        user.password_hash = hash_password(new_password)
        user.token_version += 1
        user.password_changed_at = now

        # Reset login failure and lockout information
        user.failed_login_attempts = 0
        user.locked_until = None

        # Revoke all existing refresh tokens
        revoke_all_refresh_tokens(db, user.id)

        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(user)

    return _get_user_response(db, user)
