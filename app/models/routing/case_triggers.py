from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Float, DateTime, ForeignKey, CheckConstraint, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.core.cases import Case
    from app.models.routing.triggers import Trigger


class CaseTrigger(Base):
    __tablename__ = "case_triggers"
    __table_args__ = (
        CheckConstraint(
            "confidence IS NULL OR (confidence >= 0.0 AND confidence <= 1.0)",
            name="case_trigger_confidence_range"
        ),
        Index("ix_case_triggers_case_id", "case_id"),
        Index("ix_case_triggers_trigger_id", "trigger_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    trigger_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.triggers.id", ondelete="RESTRICT"),
        nullable=False
    )
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    context: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    case: Mapped["Case"] = relationship("Case", back_populates="case_triggers")
    trigger: Mapped["Trigger"] = relationship("Trigger", back_populates="case_triggers")

