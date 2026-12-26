import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.permission import require_permission
from app.core.security import create_access_token
from app.db.dependencies import get_db
from app.models import Role, User, UserRole
from app.services.owner_bootstrap_service import bootstrap_owner


TEST_PASSWORD = "RBAC-Test-Password-123!"


def create_manager(db_session):
    bootstrap_owner(
        db=db_session,
        username="rbac_owner",
        full_name="RBAC Owner",
        password=TEST_PASSWORD,
    )

    manager_role = db_session.scalar(
        select(Role).where(Role.name == "MANAGER")
    )

    manager = User(
        username="rbac_manager",
        full_name="RBAC Manager",
        password_hash="unused-test-password-hash",
        is_active=True,
    )

    db_session.add(manager)
    db_session.flush()

    db_session.add(
        UserRole(
            user_id=manager.id,
            role_id=manager_role.id,
        )
    )
    db_session.flush()

    return manager.id


def create_user_without_role(db_session):
    user = User(
        username="rbac_no_role",
        full_name="RBAC User Without Role",
        password_hash="unused-test-password-hash",
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    return user.id


def request_protected_endpoint(
    db_session,
    permission_code,
    access_token=None,
):
    test_app = FastAPI()

    @test_app.get("/protected")
    def protected_endpoint(
        _: None = Depends(require_permission(permission_code)),
    ):
        return {"message": "Access granted"}

    def override_get_db():
        yield db_session

    test_app.dependency_overrides[get_db] = override_get_db

    headers = {}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    try:
        with TestClient(test_app) as client:
            return client.get("/protected", headers=headers)
    finally:
        test_app.dependency_overrides.clear()


def test_owner_can_access_profit_report(db_session):
    owner_id = bootstrap_owner(
        db=db_session,
        username="rbac_owner",
        full_name="RBAC Owner",
        password=TEST_PASSWORD,
    )

    token = create_access_token(owner_id)

    response = request_protected_endpoint(
        db_session,
        "report:profit:read",
        token,
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Access granted"


def test_manager_can_access_sales_endpoint(db_session):
    manager_id = create_manager(db_session)
    token = create_access_token(manager_id)

    response = request_protected_endpoint(
        db_session,
        "sales:create",
        token,
    )

    assert response.status_code == 200


def test_manager_cannot_access_profit_report(db_session):
    manager_id = create_manager(db_session)
    token = create_access_token(manager_id)

    response = request_protected_endpoint(
        db_session,
        "report:profit:read",
        token,
    )

    assert response.status_code == 403


def test_user_without_role_cannot_access_protected_endpoint(db_session):
    user_id = create_user_without_role(db_session)
    token = create_access_token(user_id)

    response = request_protected_endpoint(
        db_session,
        "sales:create",
        token,
    )

    assert response.status_code == 403


def test_unauthenticated_user_receives_401(db_session):
    response = request_protected_endpoint(
        db_session,
        "sales:create",
    )

    assert response.status_code == 401
