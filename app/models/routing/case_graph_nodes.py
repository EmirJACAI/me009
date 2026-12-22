from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import Integer, DateTime, ForeignKey, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import GraphNodeStatus

if TYPE_CHECKING:
    from app.models.routing.case_graphs import CaseGraph
    from app.models.specialist.specialists import Specialist
    from app.models.routing.case_graph_edges import CaseGraphEdge


class CaseGraphNode(Base):
    __tablename__ = "case_graph_nodes"
    __table_args__ = (
        Index("ix_case_graph_nodes_case_graph_id", "case_graph_id"),
        Index("ix_case_graph_nodes_specialist_id", "specialist_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_graph_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.case_graphs.id", ondelete="RESTRICT"),
        nullable=False
    )
    specialist_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("specialist.specialists.id", ondelete="RESTRICT"),
        nullable=True
    )
    status: Mapped[GraphNodeStatus] = mapped_column(
        SQLEnum(GraphNodeStatus, name="graph_node_status", schema="routing"),
        nullable=False,
        default=GraphNodeStatus.PENDING,
        server_default=text("'PENDING'")
    )
    priority: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )
    execution_metadata: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    case_graph: Mapped["CaseGraph"] = relationship("CaseGraph", back_populates="nodes")
    specialist: Mapped[Optional["Specialist"]] = relationship("Specialist", back_populates="graph_nodes")
    outgoing_edges: Mapped[List["CaseGraphEdge"]] = relationship(
        "CaseGraphEdge",
        foreign_keys="[CaseGraphEdge.source_node_id]",
        back_populates="source_node"
    )
    incoming_edges: Mapped[List["CaseGraphEdge"]] = relationship(
        "CaseGraphEdge",
        foreign_keys="[CaseGraphEdge.target_node_id]",
        back_populates="target_node"
    )

