from datetime import datetime

from sqlalchemy import ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Medicine(Base):
    __tablename__ = "medicines"

    id: Mapped[int] = mapped_column(primary_key=True)

    product_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    name: Mapped[str] = mapped_column(String(200),nullable=False,)

    category_id: Mapped[int] = mapped_column(
        ForeignKey("medicine_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    manufacturer_id: Mapped[int] = mapped_column(
        ForeignKey("manufacturers.id", ondelete="RESTRICT"),
        nullable=False,
    )

    strength: Mapped[str] = mapped_column(String(100),nullable=False,)
    dosage_form: Mapped[str] = mapped_column(String(50),nullable=False,)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(),nullable=False,)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )