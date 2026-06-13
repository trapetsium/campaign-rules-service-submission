from app.models.enums import CampaignStatus
from app.rules.base import CampaignRule, RuleResult
from app.schemas.campaign import CampaignRuleContext

# Pause campaigns when daily spend exceeds the configured budget limit.

class BudgetExceededRule(CampaignRule):
    rule_name = "budget_exceeded"

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        if campaign.budget_limit is not None and campaign.spend_today >= campaign.budget_limit:
            return RuleResult(
                matched=True,
                new_status=CampaignStatus.PAUSED,
                triggered_rule=self.rule_name,
                rule_details=(
                    f"Расход {campaign.spend_today} достиг лимита {campaign.budget_limit}"
                ),
            )

        return RuleResult(
            matched=False,
            new_status=None,
            triggered_rule=None,
            rule_details=None,
        )