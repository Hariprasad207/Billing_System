from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class InventoryDocumentLine(Base):
    __tablename__ = "inventory_document_lines"

    __table_args__ = (
        CheckConstraint(
            "movement_type IN ('IN', 'OUT', 'TRANSFER')",
            name="valid_movement_type",
        ),
        CheckConstraint(
            "quantity_delta <> 0",
            name="non_zero_quantity_delta",
        ),
        CheckConstraint(
            "unit_cost_snapshot >= 0",
            name="non_negative_unit_cost_snapshot",
        ),
        CheckConstraint(
            "(from_status IS NULL AND to_status IS NOT NULL) OR "
            "(from_status IS NOT NULL AND to_status IS NULL) OR "
            "(from_status IS NOT NULL AND to_status IS NOT NULL)",
            name="valid_status_transition",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    inventory_document_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_documents.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    inventory_lot_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_lots.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    movement_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    quantity_delta: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
    )

    from_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    to_status: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    unit_cost_snapshot: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )