from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class StockImportRow(Base):
    __tablename__ = "stock_import_rows"

    __table_args__ = (
        CheckConstraint(
            "row_number > 0",
            name="positive_row_number",
        ),
        CheckConstraint(
            "validation_status IN ('PENDING', 'VALID', 'INVALID')",
            name="valid_validation_status",
        ),
        CheckConstraint(
            "quantity IS NULL OR quantity > 0",
            name="positive_quantity",
        ),
        CheckConstraint(
            "unit_cost IS NULL OR unit_cost >= 0",
            name="non_negative_unit_cost",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    stock_import_batch_id: Mapped[int] = mapped_column(
        ForeignKey("stock_import_batches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    row_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    product_code: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    batch_number: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    quantity: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 3),
        nullable=True,
    )

    unit_cost: Mapped[Decimal | None] = mapped_column(
        Numeric(14, 4),
        nullable=True,
    )

    validation_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="PENDING",
        server_default="PENDING",
    )

    validation_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )