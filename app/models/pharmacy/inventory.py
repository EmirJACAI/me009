from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, CheckConstraint, Index, text, func, Numeric
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pharmacy.locations import PharmacyLocation
    from app.models.medication.medications import Medication
    from app.models.pharmacy.batches import PharmacyBatch


class PharmacyInventory(Base):
    __tablename__ = "inventory"
    __table_args__ = (
        CheckConstraint("quantity_on_hand >= 0.0", name="inventory_nonnegative_quantity"),
        Index("ix_inventory_location_id", "location_id"),
        Index("ix_inventory_medication_id", "medication_id"),
        Index("ix_inventory_batch_id", "batch_id"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    location_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("pharmacy.locations.id", ondelete="RESTRICT"),
        nullable=False
    )
    medication_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.medications.id", ondelete="RESTRICT"),
        nullable=False
    )
    batch_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("pharmacy.batches.id", ondelete="RESTRICT"),
        nullable=True
    )
    quantity_on_hand: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), nullable=False, default=Decimal("0"), server_default=text("0")
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    location: Mapped["PharmacyLocation"] = relationship("PharmacyLocation", back_populates="inventories")
    medication: Mapped["Medication"] = relationship("Medication", back_populates="inventories")
    batch: Mapped[Optional["PharmacyBatch"]] = relationship("PharmacyBatch", back_populates="inventories")

