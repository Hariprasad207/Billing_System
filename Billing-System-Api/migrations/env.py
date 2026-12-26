from logging.config import fileConfig

from alembic import context

import app.models  # noqa: F401 — registers all ORM models

from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Only these tables are included in the current development module.
# We will extend this allowlist as each module is completed.
AUTH_TABLE_NAMES = {
    "users",
    "roles",
    "permissions",
    "user_roles",
    "role_permissions",
    "system_owner",
    "refresh_tokens",
    "manager_policies",
}

target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    """Filter reflected database objects during autogeneration."""
    if type_ == "table":
        return name in AUTH_TABLE_NAMES

    return True


def include_object(object, name, type_, reflected, compare_to):
    """Filter ORM metadata objects during autogeneration."""
    if type_ == "table":
        return name in AUTH_TABLE_NAMES

    if type_ in {
        "column",
        "index",
        "unique_constraint",
        "foreign_key_constraint",
        "check_constraint",
    }:
        return object.table.name in AUTH_TABLE_NAMES

    return True


def run_migrations_offline() -> None:
    settings = get_settings()

    if not settings.database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        include_name=include_name,
        include_object=include_object,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            include_name=include_name,
            include_object=include_object,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
