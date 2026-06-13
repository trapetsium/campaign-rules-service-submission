from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import CampaignStatus


class CampaignEvaluateResponse(BaseModel):
    target_status: CampaignStatus
    triggered_rule: str | None
    rule_details: str | None


class CampaignEvaluationLogRead(BaseModel):
    id: UUID
    campaign_id: UUID
    triggered_rule: str | None
    previous_target: CampaignStatus | None
    new_target: CampaignStatus
    context: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CampaignEvaluateAllItem(BaseModel):
    campaign_id: UUID
    target_status: CampaignStatus
    triggered_rule: str | None


class CampaignEvaluateAllResponse(BaseModel):
    evaluated: int
    results: list[CampaignEvaluateAllItem]