from datetime import datetime, timezone, timedelta

import pytest
from sqlalchemy import select

from app.models import RefreshToken, Role, SystemOwner, User, UserRole
from app.services.owner_bootstrap_service import bootstrap_owner
from app.services.user_service import (
    UserNotFoundError,
    UsernameAlreadyExistError,
    ProtectedOwnerError,
    create_manager,
    get_user,
    list_users,
    reset_user_password,
    update_user,
    update_user_status,
)

TEST_PASSWORD = "User-Service-Test-123!"


def create_owner(db_session):
    return bootstrap_owner(
        db=db_session,
        username="user_service_owner",
        full_name="User Service Owner",
        password=TEST_PASSWORD,
    )


def create_manager_account(db_session):
    create_owner(db_session)

    return create_manager(
        db=db_session,
        username="manager_test",
        full_name="Test Manager",
        password=TEST_PASSWORD,
    )


def test_create_manager_success(db_session):
    manager = create_manager_account(db_session)

    assert manager["username"] == "manager_test"
    assert manager["full_name"] == "Test Manager"
    assert manager["is_active"] is True
    assert manager["roles"] == ["MANAGER"]


def test_create_manager_duplicate_username(db_session):
    create_manager_account(db_session)

    with pytest.raises(UsernameAlreadyExistError):
        create_manager(
            db=db_session,
            username="MANAGER_TEST",
            full_name="Another Manager",
            password=TEST_PASSWORD,
        )


def test_list_users(db_session):
    create_manager_account(db_session)

    users = list_users(db_session)

    assert len(users) == 2
    assert {user["username"] for user in users} == {
        "user_service_owner",
        "manager_test",
    }


def test_get_user_not_found(db_session):
    with pytest.raises(UserNotFoundError):
        get_user(db_session, 999999)


def test_update_user_full_name(db_session):
    manager = create_manager_account(db_session)

    updated = update_user(
        db_session,
        manager["id"],
        "Updated Manager",
    )

    assert updated["full_name"] == "Updated Manager"


def test_deactivate_manager_revokes_refresh_tokens(db_session):
    manager = create_manager_account(db_session)

    token = RefreshToken(
        user_id=manager["id"],
        token_hash="test-refresh-token-hash",
        expires_at=datetime.now(timezone.utc),
    )
    db_session.add(token)
    db_session.commit()

    updated = update_user_status(
        db_session,
        manager["id"],
        False,
    )

    db_session.refresh(token)

    assert updated["is_active"] is False
    assert token.revoked_at is not None


def test_owner_cannot_be_deactivated(db_session):
    owner_id = create_owner(db_session)

    with pytest.raises(ProtectedOwnerError):
        update_user_status(
            db_session,
            owner_id,
            False,
        )

    owner = db_session.get(User, owner_id)
    assert owner.is_active is True


def test_reset_manager_password(db_session):
    manager = create_manager_account(db_session)

    user = db_session.get(User, manager["id"])
    user.failed_login_attempts = 3
    user.locked_until = datetime.now(timezone.utc)

    old_token_version = user.token_version

    # Create an active refresh token for this Manager.
    refresh_token = RefreshToken(
        user_id=user.id,
        token_hash="test-refresh-token-hash",
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=7),
    )
    db_session.add(refresh_token)
    db_session.commit()

    reset_user_password(
        db_session,
        manager["id"],
        "New-Manager-Password-123!",
    )

    db_session.refresh(user)
    db_session.refresh(refresh_token)

    from app.core.security import verify_password

    assert verify_password(
        "New-Manager-Password-123!",
        user.password_hash,
    )
    assert user.failed_login_attempts == 0
    assert user.locked_until is None
    assert user.password_changed_at is not None

    # Every password reset must invalidate previous access tokens.
    assert user.token_version == old_token_version + 1

    # Every active refresh token must be revoked.
    assert refresh_token.revoked_at is not None

def test_owner_password_cannot_be_reset(db_session):
    owner_id = create_owner(db_session)

    with pytest.raises(ProtectedOwnerError):
        reset_user_password(
            db_session,
            owner_id,
            "New-Owner-Password-123!",
        )
