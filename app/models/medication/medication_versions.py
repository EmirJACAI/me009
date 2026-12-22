from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import TYPE_CHECKING

from sqlalchemy import Integer, DateTime, ForeignKey, UniqueConstraint, Index, text, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.medication.medications import Medication


class MedicationVersion(Base):
    __tablename__ = "medication_versions"
    __table_args__ = (
        CheckConstraint("version_number >= 1", name="version_number_positive"),
        UniqueConstraint("medication_id", "version_number", name="uq_medication_versions_med_version"),
        Index("ix_medication_versions_medication_id", "medication_id"),
        {"schema": "medication"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    medication_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.medications.id", ondelete="RESTRICT"),
        nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    medication: Mapped["Medication"] = relationship("Medication", back_populates="versions")

