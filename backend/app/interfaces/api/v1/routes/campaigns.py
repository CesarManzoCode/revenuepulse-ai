from __future__ import annotations

from fastapi import APIRouter, Depends

from app.interfaces.api.deps import get_campaign_service
from app.interfaces.api.v1.schemas import CampaignCreateRequest, CampaignPerformanceResponse, CampaignResponse
from app.use_cases.campaign_use_cases import CampaignService
from app.use_cases.dto import CreateCampaignCommand


router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get("", response_model=list[CampaignResponse])
def list_campaigns(status: str | None = None, service: CampaignService = Depends(get_campaign_service)):
    campaigns = service.list_campaigns(status=status)
    return [CampaignResponse.model_validate(campaign) for campaign in campaigns]


@router.post("", response_model=CampaignResponse, status_code=201)
def create_campaign(request: CampaignCreateRequest, service: CampaignService = Depends(get_campaign_service)):
    campaign = service.create_campaign(
        CreateCampaignCommand(
            name=request.name,
            slug=request.slug,
            channel=request.channel,
            status=request.status,
            budget=request.budget,
            goals=request.goals,
            metadata=request.metadata,
            started_at=request.started_at,
            ended_at=request.ended_at,
        )
    )
    return CampaignResponse.model_validate(campaign)


@router.get("/performance", response_model=list[CampaignPerformanceResponse])
def campaign_performance(service: CampaignService = Depends(get_campaign_service)):
    return [CampaignPerformanceResponse.model_validate(record) for record in service.performance()]
