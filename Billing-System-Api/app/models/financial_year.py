from datetime import date, datetime

from sqlalchemy import (CheckConstraint, Date, DateTime, String, UniqueConstraint, func)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class FinancialYear(Base):
    __tablename__ = "financial_years"

    __table_args__ = (
        CheckConstraint(
            "end_date > start_date",name = "valid_date_range",
        ),

        UniqueConstraint(
            "start_date","end_date",name="unique_date_range"
        )
    )

    id: Mapped[int] = mapped_column(primary_key = True)

    year_code: Mapped[str] = mapped_column(String(7), nullable = False, unique = True)
    start_date : Mapped[date] = mapped_column(Date, nullable = False, unique = True)
    end_date : Mapped[date] = mapped_column(Date, nullable = False)
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone = True), nullable = False, server_default = func.now())
