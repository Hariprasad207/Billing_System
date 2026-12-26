from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MedicinePackaging(Base):
    __tablename__ = "medicine_packagings"

    __table_args__ = (
        CheckConstraint(
            "conversion_factor > 0",
            name="positive_conversion_factor",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    medicine_id: Mapped[int] = mapped_column(
        ForeignKey("medicines.id", ondelete="RESTRICT"),
        nullable=False,
    )

    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units_of_measure.id", ondelete="RESTRICT"),
        nullable=False,
    )

    packaging_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    conversion_factor: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
    )

    is_base_unit: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false",
    )

    is_purchasable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    is_sellable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        nullable=False,
    )