from __future__ import annotations

from datetime import time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CampaignScheduleItem(BaseModel):
    id: UUID
    campaign_id: UUID
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time

    model_config = ConfigDict(from_attributes=True)


class CampaignScheduleSetItem(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time


class CampaignScheduleSetRequest(BaseModel):
    items: list[CampaignScheduleSetItem]