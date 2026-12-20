from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, DateTime, Enum as SQLEnum, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.enums import SpecialistStatus

if TYPE_CHECKING:
    from app.models.specialist.specialist_versions import SpecialistVersion
    from app.models.specialist.specialist_capabilities import SpecialistCapability
    from app.models.specialist.specialist_outputs import SpecialistOutput
    from app.models.routing.trigger_specialists import TriggerSpecialist
    from app.models.routing.specialist_dependencies import SpecialistDependency
    from app.models.routing.case_graph_nodes import CaseGraphNode


class Specialist(Base):
    __tablename__ = "specialists"
    __table_args__ = (
        Index("ix_specialists_category", "category"),
        {"schema": "specialist"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    code: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(128), nullable=False)
    mission: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[SpecialistStatus] = mapped_column(
        SQLEnum(SpecialistStatus, name="specialist_status", schema="specialist"),
        nullable=False,
        default=SpecialistStatus.ACTIVE,
        server_default=text("'ACTIVE'")
    )
    risk_scope: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    versions: Mapped[List["SpecialistVersion"]] = relationship("SpecialistVersion", back_populates="specialist")
    capabilities: Mapped[List["SpecialistCapability"]] = relationship("SpecialistCapability", back_populates="specialist")
    outputs: Mapped[List["SpecialistOutput"]] = relationship("SpecialistOutput", back_populates="specialist")
    trigger_specialists: Mapped[List["TriggerSpecialist"]] = relationship("TriggerSpecialist", back_populates="specialist")
    outgoing_dependencies: Mapped[List["SpecialistDependency"]] = relationship(
        "SpecialistDependency",
        foreign_keys="[SpecialistDependency.source_specialist_id]",
        back_populates="source_specialist"
    )
    incoming_dependencies: Mapped[List["SpecialistDependency"]] = relationship(
        "SpecialistDependency",
        foreign_keys="[SpecialistDependency.target_specialist_id]",
        back_populates="target_specialist"
    )
    graph_nodes: Mapped[List["CaseGraphNode"]] = relationship("CaseGraphNode", back_populates="specialist")

