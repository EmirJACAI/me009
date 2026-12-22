from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Text, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import RiskLevel

if TYPE_CHECKING:
    from app.models.core.cases import Case


class FinalSafetyDecision(Base):
    __tablename__ = "final_safety_decisions"
    __table_args__ = (
        Index("ix_final_safety_decisions_case_id", "case_id"),
        {"schema": "safety"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    approved: Mapped[bool] = mapped_column(Boolean, nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(
        SQLEnum(RiskLevel, name="risk_level", schema="core"),
        nullable=False
    )
    decision_summary: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    case: Mapped["Case"] = relationship("Case", back_populates="final_safety_decisions")

