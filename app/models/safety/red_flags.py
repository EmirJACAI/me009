from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Text, DateTime, ForeignKey, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import RedFlagSeverity

if TYPE_CHECKING:
    from app.models.core.cases import Case


class RedFlag(Base):
    __tablename__ = "red_flags"
    __table_args__ = (
        Index("ix_red_flags_case_id", "case_id"),
        Index("ix_red_flags_severity", "severity"),
        {"schema": "safety"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    severity: Mapped[RedFlagSeverity] = mapped_column(
        SQLEnum(RedFlagSeverity, name="red_flag_severity", schema="safety"),
        nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source_context: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    case: Mapped["Case"] = relationship("Case", back_populates="red_flags")

