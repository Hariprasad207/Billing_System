from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    verify_password,
)
from app.models import RefreshToken, Role, User, UserRole

MAX_FAILED_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_MINUTES = 15

class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid."""


class InvalidRefreshTokenError(Exception):
    """Raised when a refresh token is invalid or expired."""


def _get_user_roles(db: Session, user_id: int) -> list[str]:
    """Retrieve role names assigned to a user."""
    statement = (
        select(Role.name)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user_id)
        .order_by(Role.name)
    )

    return list(db.scalars(statement).all())


def revoke_all_refresh_tokens(
    db: Session,
    user_id: int,
    revoked_at: datetime | None = None,
) -> None:
    """
    Revoke all active refresh tokens for a user.

    This function participates in the caller's transaction.
    It does not commit independently.
    """
    now = revoked_at or datetime.now(timezone.utc)

    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )


def login_user(
    db: Session,
    username: str,
    password: str,
) -> dict:
    """
    Validate credentials and create access and refresh tokens.

    Failed-login counters are committed even when authentication fails.
    """
    settings = get_settings()
    normalized_username = username.strip().lower()
    now = datetime.now(timezone.utc)

    authentication_failed = False
    result = None

    with db.begin():
        user = db.scalar(
            select(User)
            .where(func.lower(User.username) == normalized_username)
            .with_for_update()
        )

        if user is None:
            authentication_failed = True

        elif not user.is_active:
            authentication_failed = True

        elif user.locked_until is not None and user.locked_until > now:
            authentication_failed = True

        elif not verify_password(password, user.password_hash):
            user.failed_login_attempts += 1

            if user.failed_login_attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
                user.locked_until = now + timedelta(
                    minutes=ACCOUNT_LOCKOUT_MINUTES
                )

            authentication_failed = True

        else:
            user.failed_login_attempts = 0
            user.locked_until = None
            user.last_login_at = now

            access_token = create_access_token(
                user.id,
                token_version=user.token_version,
            )
            refresh_token = generate_refresh_token()

            refresh_expires_at = now + timedelta(
                days=settings.jwt_refresh_token_expire_days
            )

            db.add(
                RefreshToken(
                    user_id=user.id,
                    token_hash=hash_refresh_token(refresh_token),
                    expires_at=refresh_expires_at,
                )
            )

            roles = _get_user_roles(db, user.id)

            result = {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": (
                    settings.jwt_access_token_expire_minutes * 60
                ),
                "refresh_expires_in": (
                    settings.jwt_refresh_token_expire_days * 86400
                ),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "full_name": user.full_name,
                    "is_active": user.is_active,
                    "roles": roles,
                },
            }

    # Raise only after the transaction commits.
    # Otherwise, failed-login counter updates would be rolled back.
    if authentication_failed:
        raise InvalidCredentialsError("Invalid username or password.")

    return result



def refresh_user_token(
    db: Session,
    refresh_token: str,
) -> dict:
    """
    Rotate a refresh token and issue a new access token.

    Locks are always acquired in this order:
    User -> RefreshToken.

    Reuse of a revoked refresh token revokes all active sessions
    belonging to that user.
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    token_hash = hash_refresh_token(refresh_token)

    invalid_token = False
    result = None

    with db.begin():
        # Step 1: Identify the user without acquiring a row lock.
        user_id = db.scalar(
            select(RefreshToken.user_id)
            .where(RefreshToken.token_hash == token_hash)
        )

        if user_id is None:
            invalid_token = True

        else:
            # Step 2: Always lock User before RefreshToken.
            user = db.scalar(
                select(User)
                .where(User.id == user_id)
                .with_for_update()
            )

            if user is None:
                invalid_token = True

            else:
                # Step 3: Lock and re-read the refresh token.
                # Its state must be checked again after acquiring the lock.
                stored_token = db.scalar(
                    select(RefreshToken)
                    .where(
                        RefreshToken.token_hash == token_hash,
                        RefreshToken.user_id == user.id,
                    )
                    .with_for_update()
                )

                if stored_token is None:
                    invalid_token = True

                elif stored_token.revoked_at is not None:
                    # A previously revoked token is being presented again.
                    revoke_all_refresh_tokens(
                        db,
                        user.id,
                        now,
                    )
                    invalid_token = True

                elif stored_token.expires_at <= now:
                    stored_token.revoked_at = now
                    invalid_token = True

                elif not user.is_active:
                    revoke_all_refresh_tokens(
                        db,
                        user.id,
                        now,
                    )
                    invalid_token = True

                else:
                    # Revoke the old token before issuing its replacement.
                    stored_token.revoked_at = now

                    new_refresh_token = generate_refresh_token()

                    new_refresh_expires_at = now + timedelta(
                        days=settings.jwt_refresh_token_expire_days
                    )

                    db.add(
                        RefreshToken(
                            user_id=user.id,
                            token_hash=hash_refresh_token(
                                new_refresh_token
                            ),
                            expires_at=new_refresh_expires_at,
                        )
                    )

                    result = {
                        "access_token": create_access_token(
                            user.id,
                            token_version=user.token_version,
                        ),
                        "refresh_token": new_refresh_token,
                        "token_type": "bearer",
                        "expires_in": (
                            settings.jwt_access_token_expire_minutes * 60
                        ),
                        "refresh_expires_in": (
                            settings.jwt_refresh_token_expire_days * 86400
                        ),
                    }

    # Commit revocation before returning the authentication error.
    if invalid_token:
        raise InvalidRefreshTokenError(
            "Invalid or expired refresh token."
        )

    return result


def logout_user(
    db: Session,
    refresh_token: str,
) -> None:
    """
    Revoke the presented refresh token.

    Uses the same lock order as refresh and password reset:
    User -> RefreshToken.
    """
    now = datetime.now(timezone.utc)
    token_hash = hash_refresh_token(refresh_token)

    with db.begin():
        # Step 1: Identify the user without acquiring a row lock.
        user_id = db.scalar(
            select(RefreshToken.user_id)
            .where(RefreshToken.token_hash == token_hash)
        )

        if user_id is None:
            return

        # Step 2: Lock the User first.
        user = db.scalar(
            select(User)
            .where(User.id == user_id)
            .with_for_update()
        )

        if user is None:
            return

        # Step 3: Lock the RefreshToken second.
        stored_token = db.scalar(
            select(RefreshToken)
            .where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.user_id == user.id,
            )
            .with_for_update()
        )

        if stored_token is not None and stored_token.revoked_at is None:
            stored_token.revoked_at = now
