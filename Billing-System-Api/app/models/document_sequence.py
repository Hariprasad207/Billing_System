from datetime import datetime
from sqlalchemy import (CheckConstraint, DateTime, ForeignKey,
            Integer, String, UniqueConstraint, func)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class DocumentSequence(Base):
    __tablename__ = "document_sequences"
    __table_args__ = (
        UniqueConstraint(
            "financial_year_id","document_type",name = "unique_financial_year_document_type"
        ),
        CheckConstraint(
            "last_number >= 0", name = "non_negative_last_number"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    financial_year_id: Mapped[int] = mapped_column(
        ForeignKey("financial_years.id"), nullable = False
    )
    document_type: Mapped[str] = mapped_column(String(50), nullable = False)
    last_number: Mapped[int] = mapped_column(Integer, nullable = False, default = 0,server_default = "0")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,server_default=func.now(),onupdate=func.now())
