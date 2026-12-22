from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import List, TYPE_CHECKING

from sqlalchemy import String, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.medication.medications import Medication
    from app.models.prescription.prescription_items import PrescriptionItem


class ActiveIngredient(Base):
    __tablename__ = "active_ingredients"
    __table_args__ = (
        Index("ix_active_ingredients_name", "name", unique=True),
        Index("ix_active_ingredients_normalized_name", "normalized_name", unique=True),
        {"schema": "medication"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    normalized_name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    medications: Mapped[List["Medication"]] = relationship("Medication", back_populates="active_ingredient")
    prescription_items: Mapped[List["PrescriptionItem"]] = relationship("PrescriptionItem", back_populates="active_ingredient")

