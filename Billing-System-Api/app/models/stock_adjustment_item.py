from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class StockAdjustmentItem(Base):
    __tablename__ = "stock_adjustment_items"

    __table_args__ = (
        CheckConstraint(
            "system_quantity >= 0",
            name="non_negative_system_quantity",
        ),
        CheckConstraint(
            "physical_quantity >= 0",
            name="non_negative_physical_quantity",
        ),
        CheckConstraint(
            "difference_quantity <> 0",
            name="non_zero_difference_quantity",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    stock_adjustment_id: Mapped[int] = mapped_column(
        ForeignKey("stock_adjustments.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    inventory_lot_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_lots.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    system_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    physical_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    difference_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )