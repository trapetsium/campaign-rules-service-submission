from collections.abc import Callable

from datetime import datetime

from app.models.enums import CampaignStatus
from app.rules.base import CampaignRule, RuleResult
from app.schemas.campaign import CampaignRuleContext


# Pause campaigns when the current time is outside the active schedule window.

class ScheduleRule(CampaignRule):
    rule_name = "schedule"

    def __init__(self, now_provider: Callable[[], datetime] | None = None) -> None:
        self._now_provider = now_provider or datetime.now

    def evaluate(self, campaign: CampaignRuleContext) -> RuleResult:
        if campaign.schedule_enabled is False:
            return RuleResult(False, None, None, None)

        now = self._now_provider()
        weekday = now.weekday()
        current_time = now.time()

        active_slot_found = False
        for slot in campaign.schedule:
            if slot.day_of_week == weekday and slot.start_time <= current_time <= slot.end_time:
                active_slot_found = True
                break

        if not active_slot_found:
            return RuleResult(
                matched=True,
                new_status=CampaignStatus.PAUSED,
                triggered_rule=self.rule_name,
                rule_details="Текущее время вне активного окна расписания",
            )

        return RuleResult(False, None, None, None)