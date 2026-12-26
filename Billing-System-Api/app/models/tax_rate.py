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


class TaxRate(Base):
    __tablename__ = "tax_rates"

    __table_args__ = (
        CheckConstraint(
            "cgst_percent >= 0 AND cgst_percent <= 100",
            name="valid_cgst_percent",
        ),
        CheckConstraint(
            "sgst_percent >= 0 AND sgst_percent <= 100",
            name="valid_sgst_percent",
        ),
        CheckConstraint(
            "igst_percent >= 0 AND igst_percent <= 100",
            name="valid_igst_percent",
        ),
        CheckConstraint(
            "cess_percent >= 0 AND cess_percent <= 100",
            name="valid_cess_percent",
        ),
        CheckConstraint(
            "effective_to IS NULL OR effective_to >= effective_from",
            name="valid_effective_date_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    tax_code_id: Mapped[int] = mapped_column(
        ForeignKey("tax_codes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    cgst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0",
    )

    sgst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0",
    )

    igst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0",
    )

    cess_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0",
    )

    effective_from: Mapped[date] = mapped_column(Date,nullable=False,)
    effective_to: Mapped[date | None] = mapped_column(Date,nullable=True,)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(),nullable=False,)