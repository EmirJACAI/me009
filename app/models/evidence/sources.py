from datetime import date, datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, Enum as SQLEnum, Index, text, func, Date
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import EvidenceSourceType

if TYPE_CHECKING:
    from app.models.evidence.records import EvidenceRecord
    from app.models.evidence.claim_sources import EvidenceClaimSource


class EvidenceSource(Base):
    __tablename__ = "sources"
    __table_args__ = (
        Index("ix_sources_source_type", "source_type"),
        {"schema": "evidence"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    source_type: Mapped[EvidenceSourceType] = mapped_column(
        SQLEnum(EvidenceSourceType, name="evidence_source_type", schema="evidence"),
        nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    jurisdiction: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    version: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    publication_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    metadata_info: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, nullable=True)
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

    records: Mapped[List["EvidenceRecord"]] = relationship("EvidenceRecord", back_populates="source")
    claim_sources: Mapped[List["EvidenceClaimSource"]] = relationship("EvidenceClaimSource", back_populates="source")

