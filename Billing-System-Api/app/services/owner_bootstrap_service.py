
from datetime import datetime, timezone
from decimal import Decimal

from pwdlib import PasswordHash
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models import (
    ManagerPolicy,
    Permission,
    Role,
    RolePermission,
    SystemOwner,
    User,
    UserRole,
)


PERMISSIONS = {
    "medicine:read": "View medicine records",
    "medicine:create": "Create medicines",
    "medicine:update": "Update medicines",
    "batch:read": "View medicine batches",

    "supplier:read": "View suppliers",
    "supplier:create": "Create suppliers",
    "supplier:update": "Update suppliers",

    "purchase:read": "View purchase invoices",
    "purchase:create": "Create purchase invoices",
    "purchase:receive": "Record purchase receipts",

    "inventory:read": "View inventory and stock",
    "inventory:adjustment:create": "Submit stock adjustments",
    "inventory:import:prepare": "Prepare opening stock imports",
    "inventory:adjustment:approve": "Approve stock adjustments",
    "inventory:import:approve": "Approve opening stock imports",
    "inventory:negative_override": "Authorize exceptional negative stock",

    "customer:read": "View customers",
    "customer:create": "Create customers",
    "customer:update": "Update customers",

    "sales:read": "View sales invoices",
    "sales:create": "Create sales invoices",
    "sales:finalize": "Finalize sales invoices",

    "payment:customer:create": "Record customer payments",
    "payment:supplier:create": "Record supplier payments",

    "return:customer:create": "Prepare customer returns",
    "return:supplier:create": "Prepare supplier returns",
    "return:supplier:approve": "Approve supplier returns",
    "return:exception:approve": "Approve return exceptions",

    "pricing:override": "Override selling prices within policy",
    "discount:apply": "Apply discounts within policy",

    "report:sales:read": "View sales reports",
    "report:stock:read": "View stock reports",
    "report:purchase_cost:read": "View purchase costs",
    "report:profit:read": "View profit reports",

    "user:manage": "Manage users and permissions",
    "settings:manage": "Manage pharmacy settings",
    "policy:manage": "Manage manager policies",

    "invoice:reverse": "Reverse finalized invoices",
    "audit:read": "View audit history",
}


MANAGER_PERMISSIONS = {
    "medicine:read",
    "medicine:create",
    "medicine:update",
    "batch:read",

    "supplier:read",
    "supplier:create",
    "supplier:update",

    "purchase:read",
    "purchase:create",
    "purchase:receive",

    "inventory:read",
    "inventory:adjustment:create",
    "inventory:import:prepare",

    "customer:read",
    "customer:create",
    "customer:update",

    "sales:read",
    "sales:create",
    "sales:finalize",

    "payment:customer:create",
    "payment:supplier:create",

    "return:customer:create",
    "return:supplier:create",

    "pricing:override",
    "discount:apply",

    "report:sales:read",
    "report:stock:read",
}


password_hasher = PasswordHash.recommended()


def _validate_owner_details(
    username: str,
    full_name: str,
    password: str,
) -> tuple[str, str]:
    username = username.strip().lower()
    full_name = full_name.strip()

    if not 3 <= len(username) <= 50:
        raise ValueError("Username must contain 3 to 50 characters.")

    if not full_name or len(full_name) > 150:
        raise ValueError("Full name must contain 1 to 150 characters.")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    return username, full_name


def _seed_roles(db: Session) -> dict[str, Role]:
    definitions = {
        "OWNER": "Full system administrator",
        "MANAGER": "Operational pharmacy manager",
    }

    roles = {}

    for name, description in definitions.items():
        role = db.scalar(
            select(Role).where(Role.name == name)
        )

        if role is None:
            role = Role(name=name, description=description)
            db.add(role)
            db.flush()

        roles[name] = role

    return roles


def _seed_permissions(db: Session) -> dict[str, Permission]:
    permissions = {}

    for code, description in PERMISSIONS.items():
        permission = db.scalar(
            select(Permission).where(Permission.code == code)
        )

        if permission is None:
            permission = Permission(
                code=code,
                description=description,
            )
            db.add(permission)
            db.flush()

        permissions[code] = permission

    return permissions


def _assign_permissions(
    db: Session,
    role: Role,
    permissions: dict[str, Permission],
    allowed_codes: set[str],
) -> None:
    for code in allowed_codes:
        permission = permissions[code]

        existing = db.scalar(
            select(RolePermission).where(
                RolePermission.role_id == role.id,
                RolePermission.permission_id == permission.id,
            )
        )

        if existing is None:
            db.add(
                RolePermission(
                    role_id=role.id,
                    permission_id=permission.id,
                )
            )


def bootstrap_owner(
    db: Session,
    username: str,
    full_name: str,
    password: str,
) -> int:
    """
    Create the initial system Owner.

    The caller must provide a fresh SQLAlchemy Session.
    Returns the new Owner's database ID.
    """

    username, full_name = _validate_owner_details(
        username,
        full_name,
        password,
    )

    owner_id = None

    with db.begin():
        # Serialize concurrent bootstrap attempts.
        db.execute(
            text("SELECT pg_advisory_xact_lock(2026121601)")
        )

        if db.get(SystemOwner, 1) is not None:
            raise RuntimeError(
                "System Owner already exists. Bootstrap is disabled."
            )

        existing_user = db.scalar(
            select(User).where(
                func.lower(User.username) == username
            )
        )

        if existing_user is not None:
            raise ValueError("This username is already registered.")

        roles = _seed_roles(db)
        permissions = _seed_permissions(db)

        _assign_permissions(
            db,
            roles["OWNER"],
            permissions,
            set(PERMISSIONS),
        )

        _assign_permissions(
            db,
            roles["MANAGER"],
            permissions,
            MANAGER_PERMISSIONS,
        )

        owner = User(
            username=username,
            full_name=full_name,
            password_hash=password_hasher.hash(password),
            is_active=True,
            failed_login_attempts=0,
            password_changed_at=datetime.now(timezone.utc),
        )

        db.add(owner)
        db.flush()

        owner_id = owner.id

        db.add(
            UserRole(
                user_id=owner.id,
                role_id=roles["OWNER"].id,
            )
        )

        db.add(
            SystemOwner(
                id=1,
                user_id=owner.id,
            )
        )

        if db.get(ManagerPolicy, 1) is None:
            db.add(
                ManagerPolicy(
                    id=1,
                    max_discount_percent=Decimal("0.00"),
                    max_price_change_percent=Decimal("0.00"),
                    updated_by=owner.id,
                )
            )

    return owner_id
