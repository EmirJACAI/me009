from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Text, Float, DateTime, ForeignKey, CheckConstraint, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import (
    SpecialistOutputStatus,
    RiskLevel,
    RecommendationType,
    EscalationType
)

if TYPE_CHECKING:
    from app.models.core.cases import Case
    from app.models.specialist.specialists import Specialist


class SpecialistOutput(Base):
    __tablename__ = "specialist_outputs"
    __table_args__ = (
        CheckConstraint(
            "confidence IS NULL OR (confidence >= 0.0 AND confidence <= 1.0)",
            name="specialist_output_confidence_range"
        ),
        Index("ix_specialist_outputs_case_id", "case_id"),
        Index("ix_specialist_outputs_specialist_id", "specialist_id"),
        {"schema": "specialist"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    specialist_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=False
    )
    status: Mapped[SpecialistOutputStatus] = mapped_column(
        SQLEnum(SpecialistOutputStatus, name="specialist_output_status", schema="specialist"),
        nullable=False
    )
    findings: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    safety_concerns: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    red_flags: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    interactions: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    contraindications: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    monitoring_requirements: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    missing_information: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    evidence_required: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    evidence_used: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    risk_level: Mapped[Optional[RiskLevel]] = mapped_column(
        SQLEnum(RiskLevel, name="risk_level", schema="core"),
        nullable=True
    )
    recommendation_type: Mapped[Optional[RecommendationType]] = mapped_column(
        SQLEnum(RecommendationType, name="recommendation_type", schema="specialist"),
        nullable=True
    )
    recommendation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reasoning_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    escalation: Mapped[Optional[EscalationType]] = mapped_column(
        SQLEnum(EscalationType, name="escalation_type", schema="safety"),
        nullable=True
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

    case: Mapped["Case"] = relationship("Case", back_populates="specialist_outputs")
    specialist: Mapped["Specialist"] = relationship("Specialist", back_populates="outputs")

