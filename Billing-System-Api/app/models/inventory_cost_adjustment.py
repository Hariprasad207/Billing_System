from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InventoryCostAdjustment(Base):
    __tablename__ = "inventory_cost_adjustments"

    __table_args__ = (
        CheckConstraint(
            "previous_unit_cost >= 0 AND confirmed_unit_cost >= 0",
            name="non_negative_unit_costs",
        ),
        CheckConstraint(
            "remaining_base_quantity >= 0 AND sold_base_quantity >= 0",
            name="non_negative_quantities",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    inventory_lot_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_lots.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    purchase_invoice_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("purchase_invoice_items.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    previous_unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )

    confirmed_unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )

    remaining_base_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    sold_base_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    inventory_value_adjustment: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    cogs_adjustment: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    adjusted_by: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        nullable=False,
    )