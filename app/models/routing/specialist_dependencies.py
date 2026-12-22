from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, UniqueConstraint, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.specialist.specialists import Specialist


class SpecialistDependency(Base):
    __tablename__ = "specialist_dependencies"
    __table_args__ = (
        UniqueConstraint("source_specialist_id", "target_specialist_id", name="uq_spec_dep_src_target"),
        Index("ix_specialist_dependencies_source", "source_specialist_id"),
        Index("ix_specialist_dependencies_target", "target_specialist_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    source_specialist_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=False
    )
    target_specialist_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=False
    )
    dependency_type: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    context: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    source_specialist: Mapped["Specialist"] = relationship(
        "Specialist",
        foreign_keys=[source_specialist_id],
        back_populates="outgoing_dependencies"
    )
    target_specialist: Mapped["Specialist"] = relationship(
        "Specialist",
        foreign_keys=[target_specialist_id],
        back_populates="incoming_dependencies"
    )

