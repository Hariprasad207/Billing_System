from datetime import datetime
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True,)
    username: Mapped[str] = mapped_column(String(50),nullable=False,)
    full_name: Mapped[str] = mapped_column(String(150),nullable=False,)
    password_hash: Mapped[str] = mapped_column(String(255),nullable=False,)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    token_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )
    failed_login_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),nullable=True,
        )

    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),nullable=True,
    )

    password_changed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
            Index(
                "uq_users_username_lower",
                func.lower(username),
                unique=True,
            ),
            CheckConstraint(
                "token_version >= 0",
                name="non_negative_token_version",
            ),
            CheckConstraint(
                "failed_login_attempts >= 0",
                name="non_negative_failed_login_attempts",
            ),
        )