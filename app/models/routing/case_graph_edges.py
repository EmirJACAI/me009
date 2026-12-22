from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import GraphEdgeType

if TYPE_CHECKING:
    from app.models.routing.case_graphs import CaseGraph
    from app.models.routing.case_graph_nodes import CaseGraphNode


class CaseGraphEdge(Base):
    __tablename__ = "case_graph_edges"
    __table_args__ = (
        CheckConstraint("source_node_id != target_node_id", name="ck_no_self_edge"),
        UniqueConstraint("source_node_id", "target_node_id", "edge_type", name="uq_case_graph_edges_src_tgt_type"),
        Index("ix_case_graph_edges_case_graph_id", "case_graph_id"),
        Index("ix_case_graph_edges_source_node_id", "source_node_id"),
        Index("ix_case_graph_edges_target_node_id", "target_node_id"),
        {"schema": "routing"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    case_graph_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.case_graphs.id", ondelete="RESTRICT"),
        nullable=False
    )
    source_node_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.case_graph_nodes.id", ondelete="RESTRICT"),
        nullable=False
    )
    target_node_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("routing.case_graph_nodes.id", ondelete="RESTRICT"),
        nullable=False
    )
    edge_type: Mapped[GraphEdgeType] = mapped_column(
        SQLEnum(GraphEdgeType, name="graph_edge_type", schema="routing"),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    case_graph: Mapped["CaseGraph"] = relationship("CaseGraph", back_populates="edges")
    source_node: Mapped["CaseGraphNode"] = relationship(
        "CaseGraphNode",
        foreign_keys=[source_node_id],
        back_populates="outgoing_edges"
    )
    target_node: Mapped["CaseGraphNode"] = relationship(
        "CaseGraphNode",
        foreign_keys=[target_node_id],
        back_populates="incoming_edges"
    )

