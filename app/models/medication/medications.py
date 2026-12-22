from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.medication.active_ingredients import ActiveIngredient
    from app.models.medication.medication_aliases import MedicationAlias
    from app.models.medication.medication_versions import MedicationVersion
    from app.models.prescription.prescription_items import PrescriptionItem
    from app.models.pharmacy.batches import PharmacyBatch
    from app.models.pharmacy.inventory import PharmacyInventory
    from app.models.pharmacy.prices import PharmacyPrice


class Medication(Base):
    __tablename__ = "medications"
    __table_args__ = (
        Index("ix_medications_canonical_name", "canonical_name"),
        Index("ix_medications_active_ingredient_id", "active_ingredient_id"),
        {"schema": "medication"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    canonical_name: Mapped[str] = mapped_column(String(255), nullable=False)
    brand_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    active_ingredient_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.active_ingredients.id", ondelete="RESTRICT"),
        nullable=True
    )
    strength: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    dosage_form: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    route: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    active_ingredient: Mapped[Optional["ActiveIngredient"]] = relationship("ActiveIngredient", back_populates="medications")
    aliases: Mapped[List["MedicationAlias"]] = relationship("MedicationAlias", back_populates="medication")
    versions: Mapped[List["MedicationVersion"]] = relationship("MedicationVersion", back_populates="medication")
    prescription_items: Mapped[List["PrescriptionItem"]] = relationship("PrescriptionItem", back_populates="medication")
    batches: Mapped[List["PharmacyBatch"]] = relationship("PharmacyBatch", back_populates="medication")
    inventories: Mapped[List["PharmacyInventory"]] = relationship("PharmacyInventory", back_populates="medication")
    prices: Mapped[List["PharmacyPrice"]] = relationship("PharmacyPrice", back_populates="medication")

