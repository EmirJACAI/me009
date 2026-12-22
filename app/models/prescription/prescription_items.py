from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Text, Float, Integer, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.prescription.prescriptions import Prescription
    from app.models.medication.medications import Medication
    from app.models.medication.active_ingredients import ActiveIngredient


class PrescriptionItem(Base):
    __tablename__ = "prescription_items"
    __table_args__ = (
        UniqueConstraint("prescription_id", "line_number", name="uq_prescription_items_rx_line"),
        CheckConstraint(
            "ocr_confidence IS NULL OR (ocr_confidence >= 0.0 AND ocr_confidence <= 1.0)",
            name="rx_item_ocr_confidence_range"
        ),
        CheckConstraint(
            "drug_identification_confidence IS NULL OR (drug_identification_confidence >= 0.0 AND drug_identification_confidence <= 1.0)",
            name="rx_item_drug_id_confidence_range"
        ),
        Index("ix_prescription_items_prescription_id", "prescription_id"),
        Index("ix_prescription_items_medication_id", "medication_id"),
        {"schema": "prescription"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    prescription_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("prescription.prescriptions.id", ondelete="RESTRICT"),
        nullable=False
    )
    line_number: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    medication_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.medications.id", ondelete="RESTRICT"),
        nullable=True
    )
    active_ingredient_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.active_ingredients.id", ondelete="RESTRICT"),
        nullable=True
    )
    strength: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    dosage_form: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    route: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    dose: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    frequency: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    duration: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    quantity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sig: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ocr_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    drug_identification_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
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

    prescription: Mapped["Prescription"] = relationship("Prescription", back_populates="items")
    medication: Mapped[Optional["Medication"]] = relationship("Medication", back_populates="prescription_items")
    active_ingredient: Mapped[Optional["ActiveIngredient"]] = relationship("ActiveIngredient", back_populates="prescription_items")

