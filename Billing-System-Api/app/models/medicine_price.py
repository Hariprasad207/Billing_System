from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Numeric,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class MedicinePrice(Base):
    __tablename__ = "medicine_prices"

    __table_args__ = (
        CheckConstraint(
            "selling_rate_exclusive >= 0",
            name="non_negative_selling_rate",
        ),
        CheckConstraint(
            "effective_to IS NULL OR effective_to >= effective_from",
            name="valid_effective_date_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    packaging_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_packagings.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    selling_rate_exclusive: Mapped[Decimal] = mapped_column(Numeric(12, 2),nullable=False,)
    effective_from: Mapped[date] = mapped_column(Date,nullable=False,)
    effective_to: Mapped[date | None] = mapped_column(Date,nullable=True,)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(),nullable=False,)