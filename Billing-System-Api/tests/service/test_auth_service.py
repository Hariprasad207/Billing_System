import pytest
from datetime import datetime, timezone

from app.models import User
from app.services.owner_bootstrap_service import bootstrap_owner
from app.services.auth_service import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    login_user,
    refresh_user_token,
    logout_user,
)

TEST_USERNAME = "auth_test_owner"
TEST_FULL_NAME = "Authentication Test Owner"
TEST_PASSWORD = "Auth-Test-Password-123!"


def create_test_owner(db_session):
    return bootstrap_owner(
        db=db_session,
        username=TEST_USERNAME,
        full_name=TEST_FULL_NAME,
        password=TEST_PASSWORD,
    )


def test_successful_login(db_session):
    create_test_owner(db_session)

    result = login_user(
        db=db_session,
        username=TEST_USERNAME,
        password=TEST_PASSWORD,
    )

    assert result["access_token"]
    assert result["refresh_token"]
    assert result["token_type"] == "bearer"
    assert result["expires_in"] > 0
    assert result["refresh_expires_in"] > 0

    assert result["user"]["username"] == TEST_USERNAME
    assert "OWNER" in result["user"]["roles"]


def test_invalid_password_increments_failed_attempts(db_session):
    owner_id = create_test_owner(db_session)

    with pytest.raises(InvalidCredentialsError):
        login_user(
            db=db_session,
            username=TEST_USERNAME,
            password="Wrong-Password-123!",
        )

    user = db_session.get(User, owner_id)

    assert user.failed_login_attempts == 1



def test_account_locks_after_maximum_failed_attempts(db_session):
    owner_id = create_test_owner(db_session)

    for _ in range(5):
        with pytest.raises(InvalidCredentialsError):
            login_user(
                db=db_session,
                username=TEST_USERNAME,
                password="Wrong-Password-123!",
            )

    # Verify that even the correct password is rejected while locked.
    with pytest.raises(InvalidCredentialsError):
        login_user(
            db=db_session,
            username=TEST_USERNAME,
            password=TEST_PASSWORD,
        )

    # Query only after all service calls are complete.
    user = db_session.get(User, owner_id)

    assert user.failed_login_attempts == 5
    assert user.locked_until is not None
    assert user.locked_until > datetime.now(timezone.utc)


def test_refresh_token_rotation_and_reuse_detection(db_session):
    create_test_owner(db_session)

    login_result = login_user(
        db=db_session,
        username=TEST_USERNAME,
        password=TEST_PASSWORD,
    )

    original_refresh_token = login_result["refresh_token"]

    refreshed_result = refresh_user_token(
        db=db_session,
        refresh_token=original_refresh_token,
    )

    replacement_refresh_token = refreshed_result["refresh_token"]

    assert replacement_refresh_token
    assert replacement_refresh_token != original_refresh_token

    # Reusing a rotated token must be rejected.
    with pytest.raises(InvalidRefreshTokenError):
        refresh_user_token(
            db=db_session,
            refresh_token=original_refresh_token,
        )

    # Reuse detection must revoke the replacement token too.
    with pytest.raises(InvalidRefreshTokenError):
        refresh_user_token(
            db=db_session,
            refresh_token=replacement_refresh_token,
        )


def test_logout_revokes_refresh_token(db_session):
    create_test_owner(db_session)

    login_result = login_user(
        db=db_session,
        username=TEST_USERNAME,
        password=TEST_PASSWORD,
    )

    refresh_token = login_result["refresh_token"]

    logout_user(
        db=db_session,
        refresh_token=refresh_token,
    )

    with pytest.raises(InvalidRefreshTokenError):
        refresh_user_token(
            db=db_session,
            refresh_token=refresh_token,
        )
