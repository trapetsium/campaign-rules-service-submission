from __future__ import annotations

from app.models.campaign import Campaign
from app.models.enums import CampaignStatus
from app.models.schedule import CampaignSchedule
from app.rules.budget import BudgetExceededRule
from app.rules.engine import RuleEngine
from app.rules.low_stock import LowStockRule
from app.rules.managed import ManagedDisabledRule
from app.rules.schedule import ScheduleRule
from app.schemas.campaign import CampaignRuleContext, CampaignScheduleSlot


# Build a rule context from ORM models so rules stay isolated from database details.


def build_rule_context(
    campaign: Campaign,
    schedule_items: list[CampaignSchedule] | None = None,
) -> CampaignRuleContext:
    schedule = [
        CampaignScheduleSlot(
            day_of_week=item.day_of_week,
            start_time=item.start_time,
            end_time=item.end_time,
        )
        for item in (schedule_items or [])
    ]

    return CampaignRuleContext(
        id=campaign.id,
        name=campaign.name,
        current_status=campaign.current_status,
        target_status=campaign.target_status,
        is_managed=campaign.is_managed,
        budget_limit=campaign.budget_limit,
        spend_today=campaign.spend_today,
        stock_days_left=campaign.stock_days_left,
        stock_days_min=campaign.stock_days_min,
        schedule_enabled=campaign.schedule_enabled,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
        schedule=schedule,
    )


def evaluate_campaign_rules(
    campaign: Campaign,
    schedule_items: list[CampaignSchedule] | None = None,
) -> tuple[CampaignStatus, str | None, str | None]:
    context = build_rule_context(campaign, schedule_items)

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(context)
    return result.new_status, result.triggered_rule, result.rule_details