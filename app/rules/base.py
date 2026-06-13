from __future__ import annotations

from dataclasses import dataclass

from app.models.enums import CampaignStatus
from app.schemas.campaign import CampaignRuleContext


@dataclass(slots=True)
class RuleResult:
    matched: bool
    new_status: CampaignStatus | None
    triggered_rule: str | None
    rule_details: str | None


class CampaignRule:
    rule_name: str

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        raise NotImplementedError