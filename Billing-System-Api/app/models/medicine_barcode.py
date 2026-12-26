from datetime import datetime

from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MedicineBarcode(Base):
    __tablename__ = "medicine_barcodes"

    id: Mapped[int] = mapped_column(primary_key=True)

    packaging_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_packagings.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    barcode: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        nullable=False,
    )