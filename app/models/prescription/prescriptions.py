from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Float, DateTime, ForeignKey, CheckConstraint, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import PrescriptionVerificationStatus, OcrStatus, SourceType

if TYPE_CHECKING:
    from app.models.core.cases import Case
    from app.models.prescription.ocr_results import OCRResult
    from app.models.prescription.prescription_items import PrescriptionItem


class Prescription(Base):
    __tablename__ = "prescriptions"
    __table_args__ = (
        CheckConstraint(
            "ocr_confidence IS NULL OR (ocr_confidence >= 0.0 AND ocr_confidence <= 1.0)",
            name="prescription_ocr_confidence_range"
        ),
        Index("ix_prescriptions_case_id", "case_id"),
        {"schema": "prescription"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    source: Mapped[SourceType] = mapped_column(
        SQLEnum(SourceType, name="source_type", schema="core"),
        nullable=False
    )
    image_reference: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    ocr_status: Mapped[Optional[OcrStatus]] = mapped_column(
        SQLEnum(OcrStatus, name="ocr_status", schema="prescription"),
        nullable=True,
        default=OcrStatus.PENDING,
        server_default=text("'PENDING'")
    )
    ocr_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    verification_status: Mapped[Optional[PrescriptionVerificationStatus]] = mapped_column(
        SQLEnum(PrescriptionVerificationStatus, name="verification_status", schema="prescription"),
        nullable=True,
        default=PrescriptionVerificationStatus.UNVERIFIED,
        server_default=text("'UNVERIFIED'")
    )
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

    case: Mapped["Case"] = relationship("Case", back_populates="prescriptions")
    ocr_results: Mapped[List["OCRResult"]] = relationship("OCRResult", back_populates="prescription")
    items: Mapped[List["PrescriptionItem"]] = relationship("PrescriptionItem", back_populates="prescription")

