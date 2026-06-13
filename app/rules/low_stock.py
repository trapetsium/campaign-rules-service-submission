from app.models.enums import CampaignStatus
from app.rules.base import CampaignRule, RuleResult
from app.schemas.campaign import CampaignRuleContext

# Pause campaigns when available stock days drop below the configured threshold.
class LowStockRule(CampaignRule):
    rule_name = "low_stock"

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        if (
            campaign.stock_days_min is not None
            and campaign.stock_days_left is not None
            and campaign.stock_days_left < campaign.stock_days_min
        ):
            return RuleResult(
                matched=True,
                new_status=CampaignStatus.PAUSED,
                triggered_rule=self.rule_name,
                rule_details=(
                    f"Остатков на {campaign.stock_days_left} дней, "
                    f"минимум {campaign.stock_days_min}"
                ),
            )

        return RuleResult(
            matched=False,
            new_status=None,
            triggered_rule=None,
            rule_details=None,
        )