from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.routing.triggers import Trigger
    from app.models.specialist.specialists import Specialist


class TriggerSpecialist(Base):
    __tablename__ = "trigger_specialists"
    __table_args__ = (
        UniqueConstraint("trigger_id", "specialist_id", name="uq_trigger_specialists_trig_spec"),
        Index("ix_trigger_specialists_trigger_id", "trigger_id"),
        Index("ix_trigger_specialists_specialist_id", "specialist_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    trigger_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.triggers.id", ondelete="RESTRICT"),
        nullable=False
    )
    specialist_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    trigger: Mapped["Trigger"] = relationship("Trigger", back_populates="trigger_specialists")
    specialist: Mapped["Specialist"] = relationship("Specialist", back_populates="trigger_specialists")

