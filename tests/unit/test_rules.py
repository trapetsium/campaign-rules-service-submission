from datetime import datetime, time
from decimal import Decimal
from uuid import uuid4

from app.models.enums import CampaignStatus
from app.rules.budget import BudgetExceededRule
from app.rules.engine import RuleEngine
from app.rules.low_stock import LowStockRule
from app.rules.managed import ManagedDisabledRule
from app.rules.schedule import ScheduleRule
from app.schemas.campaign import CampaignRuleContext, CampaignScheduleSlot


def build_campaign(**overrides):
    base = CampaignRuleContext(
        id=uuid4(),
        name="Test Campaign",
        current_status=CampaignStatus.ACTIVE,
        target_status=CampaignStatus.ACTIVE,
        is_managed=True,
        budget_limit=Decimal("1000"),
        spend_today=Decimal("100"),
        stock_days_left=10,
        stock_days_min=5,
        schedule_enabled=False,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        schedule=[],
    )
    return base.model_copy(update=overrides)


def test_management_disabled_has_highest_priority():
    campaign = build_campaign(is_managed=False)

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(campaign)

    assert result.triggered_rule == "management_disabled"
    assert result.new_status == CampaignStatus.ACTIVE


def test_low_stock_pauses_campaign():
    campaign = build_campaign(stock_days_left=3, stock_days_min=5)

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(campaign)

    assert result.triggered_rule == "low_stock"
    assert result.new_status == CampaignStatus.PAUSED


def test_budget_limit_equal_to_spend_pauses_campaign():
    campaign = build_campaign(budget_limit=Decimal("1000"), spend_today=Decimal("1000"))

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(campaign)

    assert result.triggered_rule == "budget_exceeded"
    assert result.new_status == CampaignStatus.PAUSED


def test_schedule_has_priority_over_budget():
    slot = CampaignScheduleSlot(
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(21, 0),
    )

    fixed_now = lambda: datetime(2026, 6, 9, 22, 30)  # Monday 22:30
    campaign = build_campaign(
        schedule_enabled=True,
        schedule=[slot],
        budget_limit=Decimal("1000"),
        spend_today=Decimal("1500"),
    )

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(now_provider=fixed_now),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(campaign)

    assert result.triggered_rule == "schedule"
    assert result.new_status == CampaignStatus.PAUSED


def test_no_rules_trigger_means_active():
    campaign = build_campaign()

    engine = RuleEngine(
        [
            ManagedDisabledRule(),
            ScheduleRule(),
            LowStockRule(),
            BudgetExceededRule(),
        ]
    )

    result = engine.evaluate(campaign)

    assert result.triggered_rule is None
    assert result.new_status == CampaignStatus.ACTIVE