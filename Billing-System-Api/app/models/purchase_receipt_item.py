from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PurchaseReceiptItem(Base):
    __tablename__ = "purchase_receipt_items"

    __table_args__ = (
        CheckConstraint(
            "received_quantity > 0",
            name="positive_received_quantity",
        ),
        CheckConstraint(
            "conversion_factor > 0",
            name="positive_conversion_factor",
        ),
        CheckConstraint(
            "mrp_amount >= 0",
            name="non_negative_mrp_amount",
        ),
        CheckConstraint(
            "purchase_rate >= 0",
            name="non_negative_purchase_rate",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    purchase_receipt_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_receipts.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    purchase_invoice_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("purchase_invoice_items.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    medicine_id: Mapped[int] = mapped_column(
        ForeignKey("medicines.id", ondelete="RESTRICT"),
        nullable=False,
    )

    packaging_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_packagings.id", ondelete="RESTRICT"),
        nullable=False,
    )

    medicine_batch_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_batches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    received_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
    )

    conversion_factor: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
    )

    mrp_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    purchase_rate: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )