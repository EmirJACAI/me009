from datetime import date, datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, UniqueConstraint, Index, text, func, Date
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.medication.medications import Medication
    from app.models.pharmacy.inventory import PharmacyInventory
    from app.models.pharmacy.storage_records import PharmacyStorageRecord


class PharmacyBatch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        UniqueConstraint("medication_id", "batch_number", name="uq_batches_med_batch_num"),
        Index("ix_batches_medication_id", "medication_id"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    medication_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.medications.id", ondelete="RESTRICT"),
        nullable=False
    )
    batch_number: Mapped[str] = mapped_column(String(128), nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    storage_requirements: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    medication: Mapped["Medication"] = relationship("Medication", back_populates="batches")
    inventories: Mapped[List["PharmacyInventory"]] = relationship("PharmacyInventory", back_populates="batch")
    storage_records: Mapped[List["PharmacyStorageRecord"]] = relationship("PharmacyStorageRecord", back_populates="batch")

