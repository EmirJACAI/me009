from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.core.cases import Case


class HumanOversightEvent(Base):
    __tablename__ = "human_oversight_events"
    __table_args__ = (
        Index("ix_human_oversight_events_case_id", "case_id"),
        Index("ix_human_oversight_events_created_at", "created_at"),
        Index("ix_human_oversight_events_actor_user_id", "actor_user_id"),
        {"schema": "audit"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    actor: Mapped[str] = mapped_column(String(128), nullable=False)
    actor_user_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("auth.users.id", ondelete="RESTRICT"),
        nullable=True
    )
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    previous_state: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    final_state: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    audit_context: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    case: Mapped["Case"] = relationship("Case", back_populates="human_oversight_events")

