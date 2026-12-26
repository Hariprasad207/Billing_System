from sqlalchemy import func, select
import app.services.owner_bootstrap_service as bootstrap_service
from app.models import (
    ManagerPolicy,
    Permission,
    Role,
    RolePermission,
    SystemOwner,
    User,
    UserRole,
)
from app.services.owner_bootstrap_service import (
    MANAGER_PERMISSIONS,
    PERMISSIONS,
    bootstrap_owner,
)

TEST_USERNAME = "test_owner"
TEST_FULL_NAME = "Test Owner"
TEST_PASSWORD = "Test-Owner-Password-123!"

def test_successful_owner_bootstrap(db_session):
    owner_id = bootstrap_owner(
        db=db_session,
        username=TEST_USERNAME,
        full_name=TEST_FULL_NAME,
        password=TEST_PASSWORD,
    )

    owner = db_session.get(User, owner_id)

    assert owner is not None
    assert owner.username == TEST_USERNAME
    assert owner.full_name == TEST_FULL_NAME
    assert owner.is_active is True

    assert bootstrap_service.password_hasher.verify(
        TEST_PASSWORD,
        owner.password_hash,
    )

    assert owner.password_hash != TEST_PASSWORD

    owner_role = db_session.scalar(
        select(Role)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(
            UserRole.user_id == owner_id,
            Role.name == "OWNER",
        )
    )

    assert owner_role is not None

    owner_permission_codes = set(
        db_session.scalars(
            select(Permission.code)
            .join(
                RolePermission,
                RolePermission.permission_id == Permission.id,
            )
            .where(RolePermission.role_id == owner_role.id)
        ).all()
    )

    assert owner_permission_codes == set(PERMISSIONS)

    assert db_session.get(SystemOwner, 1).user_id == owner_id

    policy = db_session.get(ManagerPolicy, 1)

    assert policy is not None
    assert policy.max_discount_percent == 0
    assert policy.max_price_change_percent == 0


def test_manager_receives_only_operational_permissions(db_session):
    bootstrap_owner(
        db=db_session,
        username=TEST_USERNAME,
        full_name=TEST_FULL_NAME,
        password=TEST_PASSWORD,
    )

    manager_role = db_session.scalar(
        select(Role).where(Role.name == "MANAGER")
    )

    assert manager_role is not None

    manager_permission_codes = set(
        db_session.scalars(
            select(Permission.code)
            .join(
                RolePermission,
                RolePermission.permission_id == Permission.id,
            )
            .where(RolePermission.role_id == manager_role.id)
        ).all()
    )

    assert manager_permission_codes == MANAGER_PERMISSIONS

    assert "report:profit:read" not in manager_permission_codes
    assert "report:purchase_cost:read" not in manager_permission_codes
    assert "user:manage" not in manager_permission_codes
    assert "invoice:reverse" not in manager_permission_codes
    assert "inventory:adjustment:approve" not in manager_permission_codes


def test_second_owner_bootstrap_is_rejected(db_session):
    first_owner_id = bootstrap_owner(
        db=db_session,
        username=TEST_USERNAME,
        full_name=TEST_FULL_NAME,
        password=TEST_PASSWORD,
    )

    try:
        bootstrap_owner(
            db=db_session,
            username="second_owner",
            full_name="Second Owner",
            password=TEST_PASSWORD,
        )
        assert False, "Second Owner bootstrap should have been rejected."

    except RuntimeError as exc:
        assert "System Owner already exists" in str(exc)

    assert db_session.get(SystemOwner, 1).user_id == first_owner_id

    owner_count = db_session.scalar(
        select(func.count()).select_from(User)
    )

    assert owner_count == 1


def test_failed_bootstrap_rolls_back_all_records(
    db_session,
    monkeypatch,
):
    def fail_password_hash(password):
        raise RuntimeError("Simulated password hashing failure")

    monkeypatch.setattr(
        bootstrap_service.password_hasher,
        "hash",
        fail_password_hash,
    )

    try:
        bootstrap_owner(
            db=db_session,
            username=TEST_USERNAME,
            full_name=TEST_FULL_NAME,
            password=TEST_PASSWORD,
        )
        assert False, "Bootstrap should have failed."

    except RuntimeError as exc:
        assert "Simulated password hashing failure" in str(exc)

    assert db_session.scalar(
        select(func.count()).select_from(User)
    ) == 0

    assert db_session.scalar(
        select(func.count()).select_from(Role)
    ) == 0

    assert db_session.scalar(
        select(func.count()).select_from(Permission)
    ) == 0

    assert db_session.scalar(
        select(func.count()).select_from(RolePermission)
    ) == 0

    assert db_session.scalar(
        select(func.count()).select_from(SystemOwner)
    ) == 0

    assert db_session.scalar(
        select(func.count()).select_from(ManagerPolicy)
    ) == 0
