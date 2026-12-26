import pytest
from fastapi.testclient import TestClient

from app.db.dependencies import get_db
from app.main import app
from app.services.owner_bootstrap_service import bootstrap_owner

TEST_USERNAME = "api_test_owner"
TEST_FULL_NAME = "API Test Owner"
TEST_PASSWORD = "API-Test-Password-123!"

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)


def create_test_owner(db_session):
    return bootstrap_owner(
        db=db_session,
        username=TEST_USERNAME,
        full_name=TEST_FULL_NAME,
        password=TEST_PASSWORD,
    )


def login(client):
    return client.post(
        "/api/v1/auth/login",
        json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD,
        },
    )


def test_login_endpoint_success(client, db_session):
    create_test_owner(db_session)

    response = login(client)

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["refresh_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0
    assert data["refresh_expires_in"] > 0
    assert data["user"]["username"] == TEST_USERNAME
    assert "OWNER" in data["user"]["roles"]


def test_login_endpoint_invalid_credentials(client, db_session):
    create_test_owner(db_session)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": TEST_USERNAME,
            "password": "Wrong-Password-123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"
    assert response.headers["www-authenticate"] == "Bearer"


def test_refresh_endpoint_success(client, db_session):
    create_test_owner(db_session)

    login_response = login(client)
    original_token = login_response.json()["refresh_token"]

    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": original_token},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["refresh_token"]
    assert data["refresh_token"] != original_token
    assert data["token_type"] == "bearer"


def test_refresh_endpoint_rejects_invalid_token(client):
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-refresh-token"},
    )

    assert response.status_code == 401


def test_logout_endpoint_success(client, db_session):
    create_test_owner(db_session)

    login_response = login(client)
    refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully."

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert refresh_response.status_code == 401


def test_me_endpoint_with_valid_access_token(client, db_session):
    create_test_owner(db_session)

    login_response = login(client)
    access_token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == TEST_USERNAME
    assert data["full_name"] == TEST_FULL_NAME
    assert data["is_active"] is True
    assert "OWNER" in data["roles"]


def test_me_endpoint_without_access_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_endpoint_with_invalid_access_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-access-token"},
    )

    assert response.status_code == 401
