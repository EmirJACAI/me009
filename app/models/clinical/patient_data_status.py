from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import DataStatus

if TYPE_CHECKING:
    from app.models.clinical.patient_contexts import PatientContext


class PatientDataStatus(Base):
    __tablename__ = "patient_data_status"
    __table_args__ = (
        Index("ix_patient_data_status_patient_context_id", "patient_context_id"),
        {"schema": "clinical"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    patient_context_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("clinical.patient_contexts.id", ondelete="RESTRICT"),
        nullable=False
    )
    data_field: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[DataStatus] = mapped_column(
        SQLEnum(DataStatus, name="data_status", schema="clinical"),
        nullable=False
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

    patient_context: Mapped["PatientContext"] = relationship("PatientContext", back_populates="data_statuses")

