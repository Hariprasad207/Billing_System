from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class MedicineIngredient(Base):
    __tablename__ = "medicine_ingredients"

    __table_args__ = (
        UniqueConstraint(
            "medicine_id",
            "active_ingredient_id",
            name="unique_medicine_ingredient",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    medicine_id: Mapped[int] = mapped_column(
        ForeignKey("medicines.id", ondelete="CASCADE"),
        nullable=False,
    )
    active_ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("active_ingredients.id", ondelete="RESTRICT"),
        nullable=False,
    )