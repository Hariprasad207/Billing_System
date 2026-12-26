from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MedicineBatch(Base):
    __tablename__ = "medicine_batches"

    __table_args__ = (
        UniqueConstraint(
            "medicine_id",
            "batch_number",
            name="uq_medicine_batches_medicine_batch_number",
        ),
        CheckConstraint(
            "expiry_date > manufacturing_date",
            name="valid_batch_dates",
        ),
        CheckConstraint(
            "mrp_amount >= 0",
            name="non_negative_mrp_amount",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    medicine_id: Mapped[int] = mapped_column(
        ForeignKey("medicines.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    batch_number: Mapped[str] = mapped_column(String(100),nullable=False,)
    manufacturing_date: Mapped[date] = mapped_column(Date,nullable=False,)
    expiry_date: Mapped[date] = mapped_column(Date,nullable=False,)
    mrp_packaging_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_packagings.id", ondelete="RESTRICT"),
        nullable=False,
    )
    mrp_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2),nullable=False,)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(),nullable=False,)