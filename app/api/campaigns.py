from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models.campaign import Campaign
from app.models.evaluation_log import RuleEvaluationLog
from app.models.schedule import CampaignSchedule
from app.schemas.campaign_api import CampaignCreate, CampaignRead, CampaignUpdate
from app.schemas.evaluation_api import CampaignEvaluateResponse, CampaignEvaluationLogRead
from app.schemas.schedule_api import CampaignScheduleItem, CampaignScheduleSetRequest
from app.services.evaluator import evaluate_campaign_rules
from app.schemas.evaluation_api import (
    CampaignEvaluateResponse,
    CampaignEvaluationLogRead,
    CampaignEvaluateAllItem,
    CampaignEvaluateAllResponse,
)

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignRead)
def create_campaign(
    payload: CampaignCreate,
    db: Session = Depends(get_db),
) -> Campaign:
    campaign = Campaign(**payload.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign


@router.get("", response_model=list[CampaignRead])
def list_campaigns(
    db: Session = Depends(get_db),
) -> list[Campaign]:
    stmt = select(Campaign).order_by(Campaign.created_at.desc())
    return list(db.scalars(stmt).all())

@router.get("/{campaign_id}", response_model=CampaignRead)
def get_campaign(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> Campaign:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.patch("/{campaign_id}", response_model=CampaignRead)
def update_campaign(
    campaign_id: UUID,
    payload: CampaignUpdate,
    db: Session = Depends(get_db),
) -> Campaign:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(campaign, field, value)

    db.commit()
    db.refresh(campaign)
    return campaign

@router.get("/{campaign_id}/schedule", response_model=list[CampaignScheduleItem])
def get_campaign_schedule(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> list[CampaignSchedule]:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    stmt = (
        select(CampaignSchedule)
        .where(CampaignSchedule.campaign_id == campaign_id)
        .order_by(CampaignSchedule.day_of_week, CampaignSchedule.start_time)
    )
    return list(db.scalars(stmt).all())


# Replace the entire schedule for a campaign in a single request.
@router.put("/{campaign_id}/schedule", response_model=list[CampaignScheduleItem])
def set_campaign_schedule(
    campaign_id: UUID,
    payload: CampaignScheduleSetRequest,
    db: Session = Depends(get_db),
) -> list[CampaignSchedule]:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    existing_items = db.scalars(
        select(CampaignSchedule).where(CampaignSchedule.campaign_id == campaign_id)
    ).all()

    for item in existing_items:
        db.delete(item)

    db.flush()

    new_items: list[CampaignSchedule] = []
    for item in payload.items:
        schedule_item = CampaignSchedule(
            campaign_id=campaign_id,
            day_of_week=item.day_of_week,
            start_time=item.start_time,
            end_time=item.end_time,
        )
        db.add(schedule_item)
        new_items.append(schedule_item)

    db.commit()

    for item in new_items:
        db.refresh(item)

    return new_items

@router.delete("/{campaign_id}/schedule")
def delete_campaign_schedule(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> dict[str, int | bool]:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    schedule_items = list(
        db.scalars(
            select(CampaignSchedule).where(CampaignSchedule.campaign_id == campaign_id)
        ).all()
    )

    deleted = len(schedule_items)

    for item in schedule_items:
        db.delete(item)

    db.commit()

    return {"ok": True, "deleted": deleted}

@router.post("/{campaign_id}/evaluate", response_model=CampaignEvaluateResponse)
def evaluate_campaign(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> CampaignEvaluateResponse:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    schedule_items = list(
        db.scalars(
            select(CampaignSchedule).where(CampaignSchedule.campaign_id == campaign_id)
        ).all()
    )

    previous_target = campaign.target_status
    new_target, triggered_rule, rule_details = evaluate_campaign_rules(
        campaign,
        schedule_items,
    )

    campaign.target_status = new_target

    log_entry = RuleEvaluationLog(
        campaign_id=campaign.id,
        triggered_rule=triggered_rule,
        previous_target=previous_target,
        new_target=new_target,
        context={
            "campaign_name": campaign.name,
            "current_status": campaign.current_status.value,
            "previous_target": previous_target.value if previous_target else None,
            "is_managed": campaign.is_managed,
            "budget_limit": str(campaign.budget_limit) if campaign.budget_limit is not None else None,
            "spend_today": str(campaign.spend_today),
            "stock_days_left": campaign.stock_days_left,
            "stock_days_min": campaign.stock_days_min,
            "schedule_enabled": campaign.schedule_enabled,
            "schedule_items": [
                {
                    "day_of_week": item.day_of_week,
                    "start_time": item.start_time.isoformat(),
                    "end_time": item.end_time.isoformat(),
                }
                for item in schedule_items
            ],
            "rule_details": rule_details,
        },
    )

    db.add(log_entry)
    db.commit()
    db.refresh(campaign)

    return CampaignEvaluateResponse(
        target_status=new_target,
        triggered_rule=triggered_rule,
        rule_details=rule_details,
    )

# Return evaluation history ordered from newest to oldest.
@router.get("/{campaign_id}/evaluation-history", response_model=list[CampaignEvaluationLogRead])
def get_campaign_evaluation_history(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> list[RuleEvaluationLog]:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    stmt = (
        select(RuleEvaluationLog)
        .where(RuleEvaluationLog.campaign_id == campaign_id)
        .order_by(RuleEvaluationLog.created_at.desc())
    )
    return list(db.scalars(stmt).all())

# Recalculate target_status for all campaigns and store evaluation logs for each one.
@router.post("/evaluate-all", response_model=CampaignEvaluateAllResponse)
def evaluate_all_campaigns(
    db: Session = Depends(get_db),
) -> CampaignEvaluateAllResponse:
    campaigns = list(
        db.scalars(
            select(Campaign).order_by(Campaign.created_at.desc())
        ).all()
    )

    results: list[CampaignEvaluateAllItem] = []

    for campaign in campaigns:
        schedule_items = list(
            db.scalars(
                select(CampaignSchedule).where(CampaignSchedule.campaign_id == campaign.id)
            ).all()
        )

        previous_target = campaign.target_status
        new_target, triggered_rule, rule_details = evaluate_campaign_rules(
            campaign,
            schedule_items,
        )

        campaign.target_status = new_target

        log_entry = RuleEvaluationLog(
            campaign_id=campaign.id,
            triggered_rule=triggered_rule,
            previous_target=previous_target,
            new_target=new_target,
            context={
                "campaign_name": campaign.name,
                "current_status": campaign.current_status.value,
                "previous_target": previous_target.value if previous_target else None,
                "is_managed": campaign.is_managed,
                "budget_limit": str(campaign.budget_limit) if campaign.budget_limit is not None else None,
                "spend_today": str(campaign.spend_today),
                "stock_days_left": campaign.stock_days_left,
                "stock_days_min": campaign.stock_days_min,
                "schedule_enabled": campaign.schedule_enabled,
                "schedule_items": [
                    {
                        "day_of_week": item.day_of_week,
                        "start_time": item.start_time.isoformat(),
                        "end_time": item.end_time.isoformat(),
                    }
                    for item in schedule_items
                ],
                "rule_details": rule_details,
            },
        )

        db.add(log_entry)

        results.append(
            CampaignEvaluateAllItem(
                campaign_id=campaign.id,
                target_status=new_target,
                triggered_rule=triggered_rule,
            )
        )

    db.commit()

    return CampaignEvaluateAllResponse(
        evaluated=len(results),
        results=results,
    )

# Delete a campaign by id. Related behavior depends on the current database model setup.
@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: UUID,
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    campaign = db.get(Campaign, campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")

    db.delete(campaign)
    db.commit()

    return {"ok": True}