# Rule engine checks rules in priority order and returns the first matched result.


from app.models.enums import CampaignStatus
from app.rules.base import CampaignRule, RuleResult
from app.schemas.campaign import CampaignRuleContext


class RuleEngine:
    def __init__(self, rules: list[CampaignRule]) -> None:
        self.rules = rules

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        for rule in self.rules:
            result = rule.evaluate(campaign)
            if result.matched:
                return result

        return RuleResult(
            matched=True,
            new_status=CampaignStatus.ACTIVE,
            triggered_rule=None,
            rule_details="Ограничения не сработали",
        )