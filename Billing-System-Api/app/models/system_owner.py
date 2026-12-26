from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SystemOwner(Base):
    __tablename__ = "system_owner"

    __table_args__ = (
        CheckConstraint("id = 1", name="singleton"),
        UniqueConstraint("user_id", name="unique_system_owner_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )