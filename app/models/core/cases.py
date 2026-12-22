from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, Float, CheckConstraint, Enum as SQLEnum, Index, text, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import CaseStatus, SourceType, RiskLevel

if TYPE_CHECKING:
    from app.models.core.case_metadata import CaseMetadata
    from app.models.clinical.patient_contexts import PatientContext
    from app.models.clinical.allergies import Allergy
    from app.models.clinical.conditions import MedicalCondition
    from app.models.clinical.symptoms import Symptom
    from app.models.clinical.labs import LabResult
    from app.models.clinical.vital_signs import VitalSign
    from app.models.prescription.prescriptions import Prescription
    from app.models.specialist.specialist_outputs import SpecialistOutput
    from app.models.routing.case_graphs import CaseGraph
    from app.models.routing.case_triggers import CaseTrigger
    from app.models.safety.risk_assessments import RiskAssessment
    from app.models.safety.red_flags import RedFlag
    from app.models.safety.escalations import Escalation
    from app.models.safety.conflicts import Conflict
    from app.models.safety.independent_checks import IndependentCheck
    from app.models.safety.final_safety_decisions import FinalSafetyDecision
    from app.models.evidence.claims import EvidenceClaim
    from app.models.audit.events import AuditEvent
    from app.models.audit.human_oversight_events import HumanOversightEvent


class Case(Base):
    __tablename__ = "cases"
    __table_args__ = (
        CheckConstraint("current_confidence >= 0.0 AND current_confidence <= 1.0", name="confidence_range"),
        Index("ix_cases_created_by_user_id", "created_by_user_id"),
        Index("ix_cases_status", "status"),
        Index("ix_cases_created_at", "created_at"),
        {"schema": "core"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_number: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    status: Mapped[CaseStatus] = mapped_column(
        SQLEnum(CaseStatus, name="case_status", schema="core"),
        nullable=False,
        default=CaseStatus.RECEIVED,
        server_default=text("'RECEIVED'")
    )
    context: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    source_type: Mapped[SourceType] = mapped_column(
        SQLEnum(SourceType, name="source_type", schema="core"),
        nullable=False
    )
    current_risk_level: Mapped[Optional[RiskLevel]] = mapped_column(
        SQLEnum(RiskLevel, name="risk_level", schema="core"),
        nullable=True
    )
    current_confidence: Mapped[float] = mapped_column(
        Float, nullable=False, default=0.0, server_default=text("0")
    )
    created_by_user_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("auth.users.id", ondelete="RESTRICT"),
        nullable=True
    )
    final_decision: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    final_status: Mapped[Optional[CaseStatus]] = mapped_column(
        SQLEnum(CaseStatus, name="case_status", schema="core"),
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

    # Relationships
    metadata_entries: Mapped[List["CaseMetadata"]] = relationship("CaseMetadata", back_populates="case")
    patient_context: Mapped[Optional["PatientContext"]] = relationship("PatientContext", back_populates="case", uselist=False)
    allergies: Mapped[List["Allergy"]] = relationship("Allergy", back_populates="case")
    conditions: Mapped[List["MedicalCondition"]] = relationship("MedicalCondition", back_populates="case")
    symptoms: Mapped[List["Symptom"]] = relationship("Symptom", back_populates="case")
    labs: Mapped[List["LabResult"]] = relationship("LabResult", back_populates="case")
    vital_signs: Mapped[List["VitalSign"]] = relationship("VitalSign", back_populates="case")
    prescriptions: Mapped[List["Prescription"]] = relationship("Prescription", back_populates="case")
    specialist_outputs: Mapped[List["SpecialistOutput"]] = relationship("SpecialistOutput", back_populates="case")
    case_graphs: Mapped[List["CaseGraph"]] = relationship("CaseGraph", back_populates="case")
    case_triggers: Mapped[List["CaseTrigger"]] = relationship("CaseTrigger", back_populates="case")
    risk_assessments: Mapped[List["RiskAssessment"]] = relationship("RiskAssessment", back_populates="case")
    red_flags: Mapped[List["RedFlag"]] = relationship("RedFlag", back_populates="case")
    escalations: Mapped[List["Escalation"]] = relationship("Escalation", back_populates="case")
    conflicts: Mapped[List["Conflict"]] = relationship("Conflict", back_populates="case")
    independent_checks: Mapped[List["IndependentCheck"]] = relationship("IndependentCheck", back_populates="case")
    final_safety_decisions: Mapped[List["FinalSafetyDecision"]] = relationship("FinalSafetyDecision", back_populates="case")
    evidence_claims: Mapped[List["EvidenceClaim"]] = relationship("EvidenceClaim", back_populates="case")
    audit_events: Mapped[List["AuditEvent"]] = relationship("AuditEvent", back_populates="case")
    human_oversight_events: Mapped[List["HumanOversightEvent"]] = relationship("HumanOversightEvent", back_populates="case")

