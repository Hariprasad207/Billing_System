from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class StockBalance(Base):
    __tablename__ = "stock_balances"

    __table_args__ = (
        UniqueConstraint(
            "inventory_lot_id",
            "stock_status",
            name="uq_stock_balances_lot_status",
        ),
        CheckConstraint(
            "stock_status IN ('SELLABLE', 'QUARANTINE', 'DAMAGED', 'EXPIRED')",
            name="valid_stock_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    inventory_lot_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_lots.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    stock_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3),
        nullable=False,
        default=Decimal("0"),
        server_default="0",
    )