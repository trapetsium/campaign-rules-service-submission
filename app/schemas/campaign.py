from __future__ import annotations

from datetime import datetime, time
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import CampaignStatus


class CampaignScheduleSlot(BaseModel):
    day_of_week: int
    start_time: time
    end_time: time


class CampaignRuleContext(BaseModel):
    id: UUID
    name: str
    current_status: CampaignStatus
    target_status: CampaignStatus | None = None
    is_managed: bool
    budget_limit: Decimal | None = None
    spend_today: Decimal
    stock_days_left: int | None = None
    stock_days_min: int | None = None
    schedule_enabled: bool
    created_at: datetime
    updated_at: datetime
    schedule: list[CampaignScheduleSlot] = []

    model_config = ConfigDict(from_attributes=True)