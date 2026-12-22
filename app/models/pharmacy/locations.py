from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, Index, text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pharmacy.inventory import PharmacyInventory
    from app.models.pharmacy.prices import PharmacyPrice
    from app.models.pharmacy.storage_records import PharmacyStorageRecord


class PharmacyLocation(Base):
    __tablename__ = "locations"
    __table_args__ = (
        Index("ix_locations_name", "name"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    license_number: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    details: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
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

    inventories: Mapped[List["PharmacyInventory"]] = relationship("PharmacyInventory", back_populates="location")
    prices: Mapped[List["PharmacyPrice"]] = relationship("PharmacyPrice", back_populates="location")
    storage_records: Mapped[List["PharmacyStorageRecord"]] = relationship("PharmacyStorageRecord", back_populates="location")

