from app.rules.base import CampaignRule, RuleResult
from app.schemas.campaign import CampaignRuleContext

# Pause campaigns that are not managed by the system.
class ManagedDisabledRule(CampaignRule):
    rule_name = "management_disabled"

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        if campaign.is_managed is False:
            return RuleResult(
                matched=True,
                new_status=campaign.target_status,
                triggered_rule=self.rule_name,
                rule_details="Автоматическое управление выключено",
            )

        return RuleResult(
            matched=False,
            new_status=None,
            triggered_rule=None,
            rule_details=None,
        )