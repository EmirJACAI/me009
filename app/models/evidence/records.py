from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import Text, DateTime, ForeignKey, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EvidenceVerificationStatus

if TYPE_CHECKING:
    from app.models.evidence.sources import EvidenceSource
    from app.models.evidence.claim_sources import EvidenceClaimSource


class EvidenceRecord(Base):
    __tablename__ = "records"
    __table_args__ = (
        Index("ix_records_source_id", "source_id"),
        {"schema": "evidence"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    source_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("evidence.sources.id", ondelete="RESTRICT"),
        nullable=False
    )
    verification_status: Mapped[EvidenceVerificationStatus] = mapped_column(
        SQLEnum(EvidenceVerificationStatus, name="evidence_verification_status", schema="evidence"),
        nullable=False
    )
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    record_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    source: Mapped["EvidenceSource"] = relationship("EvidenceSource", back_populates="records")
    claim_sources: Mapped[List["EvidenceClaimSource"]] = relationship("EvidenceClaimSource", back_populates="evidence_record")

