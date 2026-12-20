from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, text, func, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import CaseGraphStatus

if TYPE_CHECKING:
    from app.models.core.cases import Case
    from app.models.routing.case_graph_nodes import CaseGraphNode
    from app.models.routing.case_graph_edges import CaseGraphEdge


class CaseGraph(Base):
    __tablename__ = "case_graphs"
    __table_args__ = (
        Index("ix_case_graphs_case_id", "case_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("core.cases.id", ondelete="RESTRICT"),
        nullable=False
    )
    status: Mapped[CaseGraphStatus] = mapped_column(
        SQLEnum(CaseGraphStatus, name="graph_status", schema="routing"),
        nullable=False,
        default=CaseGraphStatus.PENDING,
        server_default=text("'PENDING'")
    )
    graph_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    case: Mapped["Case"] = relationship("Case", back_populates="case_graphs")
    nodes: Mapped[List["CaseGraphNode"]] = relationship("CaseGraphNode", back_populates="case_graph")
    edges: Mapped[List["CaseGraphEdge"]] = relationship("CaseGraphEdge", back_populates="case_graph")

