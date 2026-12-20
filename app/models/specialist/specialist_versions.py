from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import TYPE_CHECKING

from sqlalchemy import Integer, DateTime, ForeignKey, UniqueConstraint, Index, text, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.specialist.specialists import Specialist


class SpecialistVersion(Base):
    __tablename__ = "specialist_versions"
    __table_args__ = (
        CheckConstraint("version_number >= 1", name="version_number_positive"),
        UniqueConstraint("specialist_id", "version_number", name="uq_specialist_versions_spec_version"),
        Index("ix_specialist_versions_specialist_id", "specialist_id"),
        {"schema": "specialist"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    specialist_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    config: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    specialist: Mapped["Specialist"] = relationship("Specialist", back_populates="versions")

