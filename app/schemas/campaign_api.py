from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import CampaignStatus


class CampaignCreate(BaseModel):
    name: str
    current_status: CampaignStatus = CampaignStatus.ACTIVE
    target_status: CampaignStatus | None = None
    is_managed: bool = True
    budget_limit: Decimal | None = None
    spend_today: Decimal = Decimal("0.00")
    stock_days_left: int | None = None
    stock_days_min: int | None = None
    schedule_enabled: bool = False


class CampaignUpdate(BaseModel):
    name: str | None = None
    current_status: CampaignStatus | None = None
    target_status: CampaignStatus | None = None
    is_managed: bool | None = None
    budget_limit: Decimal | None = None
    spend_today: Decimal | None = None
    stock_days_left: int | None = None
    stock_days_min: int | None = None
    schedule_enabled: bool | None = None


class CampaignRead(BaseModel):
    id: UUID
    name: str
    current_status: CampaignStatus
    target_status: CampaignStatus | None
    is_managed: bool
    budget_limit: Decimal | None
    spend_today: Decimal
    stock_days_left: int | None
    stock_days_min: int | None
    schedule_enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)