from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, text, func, Numeric, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pharmacy.locations import PharmacyLocation
    from app.models.pharmacy.batches import PharmacyBatch


class PharmacyStorageRecord(Base):
    __tablename__ = "storage_records"
    __table_args__ = (
        CheckConstraint(
            "temperature_celsius IS NULL OR temperature_celsius >= -273.15",
            name="storage_temperature_floor"
        ),
        CheckConstraint(
            "humidity_percent IS NULL OR (humidity_percent >= 0 AND humidity_percent <= 100)",
            name="storage_humidity_range"
        ),
        Index("ix_storage_records_location_id", "location_id"),
        Index("ix_storage_records_batch_id", "batch_id"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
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
    temperature_celsius: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2), nullable=True)
    humidity_percent: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    location: Mapped["PharmacyLocation"] = relationship("PharmacyLocation", back_populates="storage_records")
    batch: Mapped[Optional["PharmacyBatch"]] = relationship("PharmacyBatch", back_populates="storage_records")

