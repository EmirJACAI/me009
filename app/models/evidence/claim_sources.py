from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.evidence.claims import EvidenceClaim
    from app.models.evidence.sources import EvidenceSource
    from app.models.evidence.records import EvidenceRecord


class EvidenceClaimSource(Base):
    __tablename__ = "claim_sources"
    __table_args__ = (
        UniqueConstraint("claim_id", "source_id", "evidence_record_id", name="uq_claim_sources_claim_src_rec"),
        Index("ix_claim_sources_claim_id", "claim_id"),
        Index("ix_claim_sources_source_id", "source_id"),
        Index("ix_claim_sources_evidence_record_id", "evidence_record_id"),
        {"schema": "evidence"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    claim_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("evidence.claims.id", ondelete="RESTRICT"),
        nullable=False
    )
    source_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("evidence.sources.id", ondelete="RESTRICT"),
        nullable=False
    )
    evidence_record_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("evidence.records.id", ondelete="RESTRICT"),
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    claim: Mapped["EvidenceClaim"] = relationship("EvidenceClaim", back_populates="claim_sources")
    source: Mapped["EvidenceSource"] = relationship("EvidenceSource", back_populates="claim_sources")
    evidence_record: Mapped[Optional["EvidenceRecord"]] = relationship("EvidenceRecord", back_populates="claim_sources")

