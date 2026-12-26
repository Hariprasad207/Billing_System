from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_db
from app.core.security import create_access_token
from app.db.dependencies import get_db as database_dependency
from app.main import app
from app.models import RefreshToken, User
from app.services.owner_bootstrap_service import bootstrap_owner
from app.services.user_service import create_manager

TEST_PASSWORD = "User-Service-Test-123!"
NEW_PASSWORD = "New-Manager-Password-123!"

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[database_dependency] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def create_owner(db_session):
    return bootstrap_owner(
        db=db_session,
        username="api_test_owner",
        full_name="API Test Owner",
        password=TEST_PASSWORD,
    )


def create_manager_account(db_session):
    create_owner(db_session)

    return create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )


def owner_headers(owner_id):
    token = create_access_token(owner_id)
    return {"Authorization": f"Bearer {token}"}


def manager_headers(manager_id):
    token = create_access_token(manager_id)
    return {"Authorization": f"Bearer {token}"}

def test_owner_can_list_users(client, db_session):
    owner_id = create_owner(db_session)

    response = client.get(
        "/api/v1/users",
        headers=owner_headers(owner_id),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["username"] == "api_test_owner"


def test_owner_can_create_manager(client, db_session):
    owner_id = create_owner(db_session)

    response = client.post(
        "/api/v1/users",
        headers=owner_headers(owner_id),
        json={
            "username": "new_manager",
            "full_name": "New Manager",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "new_manager"
    assert data["full_name"] == "New Manager"
    assert data["is_active"] is True
    assert data["roles"] == ["MANAGER"]
    assert "password_hash" not in data


def test_owner_can_get_user(client, db_session):
    owner_id = create_owner(db_session)

    manager = create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )

    response = client.get(
        f"/api/v1/users/{manager['id']}",
        headers=owner_headers(owner_id),
    )

    assert response.status_code == 200
    assert response.json()["username"] == "api_test_manager"


def test_owner_can_update_user(client, db_session):
    owner_id = create_owner(db_session)

    manager = create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )

    response = client.patch(
        f"/api/v1/users/{manager['id']}",
        headers=owner_headers(owner_id),
        json={"full_name": "Updated Manager"},
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Manager"


def test_owner_can_deactivate_manager(client, db_session):
    owner_id = create_owner(db_session)

    manager = create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )

    response = client.patch(
        f"/api/v1/users/{manager['id']}/status",
        headers=owner_headers(owner_id),
        json={"is_active": False},
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False

def test_owner_can_reset_manager_password(client, db_session):
    owner_id = create_owner(db_session)

    manager = create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )

    manager_id = manager["id"]

    # Capture an access token before password reset.
    old_access_token = create_access_token(manager_id)

    reset_response = client.post(
        f"/api/v1/users/{manager_id}/reset-password",
        headers=owner_headers(owner_id),
        json={"new_password": NEW_PASSWORD},
    )

    assert reset_response.status_code == 200
    assert reset_response.json()["username"] == "api_test_manager"
    assert "password_hash" not in reset_response.json()

    # The previously issued access token must now be rejected.
    old_token_response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {old_access_token}"
        },
    )

    assert old_token_response.status_code == 401


def test_manager_cannot_list_users(client, db_session):
    manager = create_manager_account(db_session)

    response = client.get(
        "/api/v1/users",
        headers=manager_headers(manager["id"]),
    )

    assert response.status_code == 403

def test_manager_cannot_create_another_manager(client, db_session):
    manager = create_manager_account(db_session)

    response = client.post(
        "/api/v1/users",
        headers=manager_headers(manager["id"]),
        json={
            "username": "another_manager",
            "full_name": "Another Manager",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_list_users(client):
    response = client.get("/api/v1/users")

    assert response.status_code == 401

def test_duplicate_username_returns_409(client, db_session):
    owner_id = create_owner(db_session)

    create_manager(
        db=db_session,
        username="existing_manager",
        full_name="Existing Manager",
        password=TEST_PASSWORD,
    )

    response = client.post(
        "/api/v1/users",
        headers=owner_headers(owner_id),
        json={
            "username": "EXISTING_MANAGER",
            "full_name": "Duplicate Manager",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 409


def test_nonexistent_user_returns_404(client, db_session):
    owner_id = create_owner(db_session)

    response = client.get(
        "/api/v1/users/999999",
        headers=owner_headers(owner_id),
    )

    assert response.status_code == 404


def test_short_password_returns_422(client, db_session):
    owner_id = create_owner(db_session)

    response = client.post(
        "/api/v1/users",
        headers=owner_headers(owner_id),
        json={
            "username": "short_password_user",
            "full_name": "Short Password User",
            "password": "short",
        },
    )

    assert response.status_code == 422

def test_owner_cannot_deactivate_own_account(client, db_session):
    owner_id = create_owner(db_session)

    response = client.patch(
        f"/api/v1/users/{owner_id}/status",
        headers=owner_headers(owner_id),
        json={"is_active": False},
    )

    assert response.status_code == 403


def test_owner_password_cannot_be_reset_through_user_management(
    client,
    db_session,
):
    owner_id = create_owner(db_session)

    response = client.post(
        f"/api/v1/users/{owner_id}/reset-password",
        headers=owner_headers(owner_id),
        json={"new_password": NEW_PASSWORD},
    )

    assert response.status_code == 403

def test_deactivated_manager_cannot_use_existing_access_token(
    client,
    db_session,
):
    owner_id = create_owner(db_session)

    manager = create_manager(
        db=db_session,
        username="api_test_manager",
        full_name="API Test Manager",
        password=TEST_PASSWORD,
    )

    manager_token_headers = manager_headers(manager["id"])

    deactivate_response = client.patch(
        f"/api/v1/users/{manager['id']}/status",
        headers=owner_headers(owner_id),
        json={"is_active": False},
    )

    assert deactivate_response.status_code == 200

    response = client.get(
        "/api/v1/auth/me",
        headers=manager_token_headers,
    )

    assert response.status_code == 401
