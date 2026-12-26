from datetime import datetime

from sqlalchemy import Boolean, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(primary_key=True)
    supplier_code: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        unique=True,
    )
    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,
    )
    contact_person: Mapped[str | None] = mapped_column(String(150),nullable=True,)
    phone: Mapped[str | None] = mapped_column(String(20),nullable=True,)
    email: Mapped[str | None] = mapped_column(String(255),nullable=True,)
    gstin: Mapped[str | None] = mapped_column(String(15),nullable=True,)
    address: Mapped[str | None] = mapped_column(Text,nullable=True,)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(),nullable=False,)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )