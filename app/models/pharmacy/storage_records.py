from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pharmacy.locations import PharmacyLocation
    from app.models.pharmacy.batches import PharmacyBatch


class PharmacyStorageRecord(Base):
    __tablename__ = "storage_records"
    __table_args__ = (
        Index("ix_storage_records_location_id", "location_id"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    location_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("pharmacy.locations.id", ondelete="RESTRICT"),
        nullable=False
    )
    batch_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("pharmacy.batches.id", ondelete="RESTRICT"),
        nullable=True
    )
    temperature_celsius: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    humidity_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    location: Mapped["PharmacyLocation"] = relationship("PharmacyLocation", back_populates="storage_records")
    batch: Mapped[Optional["PharmacyBatch"]] = relationship("PharmacyBatch", back_populates="storage_records")

