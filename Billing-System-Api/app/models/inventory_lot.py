from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InventoryLot(Base):
    __tablename__ = "inventory_lots"

    __table_args__ = (
        CheckConstraint(
            "received_base_quantity > 0",
            name="positive_received_base_quantity",
        ),
        CheckConstraint(
            "unit_cost >= 0",
            name="non_negative_unit_cost",
        ),
        CheckConstraint(
            "cost_status IN ('PROVISIONAL', 'CONFIRMED')",
            name="valid_cost_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    medicine_batch_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_batches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    source_receipt_item_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_receipt_items.id", ondelete="RESTRICT"),
        nullable=False,
        unique=True,
    )

    received_base_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    unit_cost: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )

    cost_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="CONFIRMED",
        server_default="CONFIRMED",
    )

    received_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        nullable=False,
    )