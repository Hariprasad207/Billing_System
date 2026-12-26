from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PurchaseInvoiceItem(Base):
    __tablename__ = "purchase_invoice_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="positive_quantity",
        ),
        CheckConstraint(
            "purchase_rate >= 0",
            name="non_negative_purchase_rate",
        ),
        CheckConstraint(
            "discount_amount >= 0",
            name="non_negative_discount",
        ),
        CheckConstraint(
            "taxable_amount >= 0",
            name="non_negative_taxable_amount",
        ),
        CheckConstraint(
            "total_tax >= 0",
            name="non_negative_total_tax",
        ),
        CheckConstraint(
            "line_total >= 0",
            name="non_negative_line_total",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    purchase_invoice_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_invoices.id", ondelete="RESTRICT"),
        nullable=False,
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

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
    )

    conversion_factor: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
    )

    purchase_rate: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )

    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0",
    )

    taxable_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    hsn_code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    cgst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    sgst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    igst_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    cess_percent: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    total_tax: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    line_total: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )