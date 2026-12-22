from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, CheckConstraint, Index, text, func, Numeric
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.pharmacy.locations import PharmacyLocation
    from app.models.medication.medications import Medication


class PharmacyPrice(Base):
    __tablename__ = "prices"
    __table_args__ = (
        CheckConstraint("unit_price >= 0.0", name="price_nonnegative_unit_price"),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="price_currency_format"),
        Index("ix_prices_medication_id", "medication_id"),
        Index("ix_prices_location_id", "location_id"),
        {"schema": "pharmacy"}
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4, server_default=text("gen_random_uuid()"))
    location_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("pharmacy.locations.id", ondelete="RESTRICT"),
        nullable=True
    )
    medication_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("medication.medications.id", ondelete="RESTRICT"),
        nullable=False
    )
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    effective_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
    )

    location: Mapped[Optional["PharmacyLocation"]] = relationship("PharmacyLocation", back_populates="prices")
    medication: Mapped["Medication"] = relationship("Medication", back_populates="prices")

