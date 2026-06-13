from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.enums import CampaignStatus


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    current_status: Mapped[CampaignStatus] = mapped_column(
        Enum(CampaignStatus, name="campaign_status"),
        nullable=False,
        default=CampaignStatus.ACTIVE,
    )
    target_status: Mapped[CampaignStatus | None] = mapped_column(
        Enum(CampaignStatus, name="campaign_status"),
        nullable=True,
    )

    is_managed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    budget_limit: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    spend_today: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))

    stock_days_left: Mapped[int | None] = mapped_column(nullable=True)
    stock_days_min: Mapped[int | None] = mapped_column(nullable=True)

    schedule_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )