from datetime import datetime
from sqlalchemy import( CheckConstraint, DateTime, String, func)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class PharmacySettings(Base):
    __tablename__ = "pharmacy_settings"
    __table_args__ = (
        CheckConstraint(
            "id = 1" , name = "singleton_id"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key = True)
    pharmacy_name : Mapped[str | None] = mapped_column(String(200), nullable = True)
    gstin : Mapped[str | None] = mapped_column(String(15), nullable = True)

    phone : Mapped[str | None] = mapped_column(String(15), nullable = True)
    email : Mapped[str | None] = mapped_column(String(254), nullable = True)

    address_line1 : Mapped[str | None] = mapped_column(String(255), nullable = True)
    address_line2 : Mapped[str | None] = mapped_column(String(255), nullable = True)
    city : Mapped[str | None] = mapped_column(String(100), nullable = True)
    state_code : Mapped[str | None] = mapped_column(String(2), nullable = True)
    pincode : Mapped[str | None] = mapped_column(String(6), nullable = True)

    created_at : Mapped[datetime] = mapped_column(DateTime(timezone = True), nullable = False, server_default = func.now())
    updated_at : Mapped[datetime] = mapped_column(DateTime(timezone = True), nullable = False, server_default = func.now(), onupdate = func.now())
