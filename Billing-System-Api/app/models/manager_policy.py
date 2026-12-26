from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class ManagerPolicy(Base):
    __tablename__ = "manager_policies"

    __table_args__ = (
        CheckConstraint("id = 1", name="singleton"),
        CheckConstraint(
            "max_discount_percent >= 0 AND max_discount_percent <= 100",
            name="valid_max_discount_percent",
        ),
        CheckConstraint(
            "max_price_change_percent >= 0",
            name="valid_max_price_change_percent",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    max_discount_percent: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )

    max_price_change_percent: Mapped[Decimal] = mapped_column(
        Numeric(7, 2),
        nullable=False,
    )

    updated_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )