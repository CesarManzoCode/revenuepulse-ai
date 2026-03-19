from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile

from app.interfaces.api.deps import get_csv_import_service, get_lead_service
from app.interfaces.api.v1.schemas import (
    ImportLeadsResponse,
    InteractionCreateRequest,
    InteractionResponse,
    LeadCreateRequest,
    LeadDetailResponse,
    LeadResponse,
    LeadScoreResponse,
    MessageRecommendationResponse,
    PipelineLeadCard,
    PipelineResponse,
)
from app.use_cases.dto import AddInteractionCommand, CreateLeadCommand
from app.use_cases.lead_use_cases import LeadService


router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get("", response_model=list[LeadResponse])
def list_leads(
    status: str | None = Query(default=None),
    source: str | None = Query(default=None),
    campaign_id: UUID | None = Query(default=None),
    q: str | None = Query(default=None),
    service: LeadService = Depends(get_lead_service),
):
    leads = service.list_leads(status=status, source=source, campaign_id=campaign_id, query=q)
    return [LeadResponse.model_validate(lead) for lead in leads]


@router.get("/pipeline", response_model=PipelineResponse)
def get_pipeline(service: LeadService = Depends(get_lead_service)):
    pipeline = service.get_pipeline()
    stages = {
        stage: [
            PipelineLeadCard(
                id=lead.id,
                full_name=lead.full_name,
                company_name=lead.company_name,
                score=lead.score,
                expected_value=lead.expected_value,
                recommended_next_step=lead.recommended_next_step,
                owner=lead.owner,
                source=lead.source,
            )
            for lead in leads
        ]
        for stage, leads in pipeline.items()
    }
    return PipelineResponse(stages=stages)


@router.get("/{lead_id}", response_model=LeadDetailResponse)
def get_lead(lead_id: UUID, service: LeadService = Depends(get_lead_service)):
    profile = service.get_lead_profile(lead_id)
    return LeadDetailResponse(
        lead=LeadResponse.model_validate(profile.lead),
        interactions=[InteractionResponse.model_validate(item) for item in profile.interactions],
    )


@router.post("", response_model=LeadResponse, status_code=201)
def create_lead(request: LeadCreateRequest, service: LeadService = Depends(get_lead_service)):
    lead = service.create_lead(
        CreateLeadCommand(
            full_name=request.full_name,
            company_name=request.company_name,
            email=request.email,
            phone=request.phone,
            source=request.source,
            campaign_slug=request.campaign_slug,
            expected_value=request.expected_value,
            owner=request.owner,
            tags=request.tags,
            notes=request.notes,
            metadata=request.metadata,
        )
    )
    return LeadResponse.model_validate(lead)


@router.post("/import/csv", response_model=ImportLeadsResponse)
async def import_leads_csv(
    file: UploadFile = File(...),
    importer=Depends(get_csv_import_service),
    service: LeadService = Depends(get_lead_service),
):
    content = await file.read()
    commands = importer.parse(content)
    leads = service.import_leads(commands)
    return ImportLeadsResponse(
        imported_count=len(leads),
        leads=[LeadResponse.model_validate(lead) for lead in leads],
    )


@router.post("/{lead_id}/interactions", response_model=InteractionResponse, status_code=201)
def add_interaction(
    lead_id: UUID,
    request: InteractionCreateRequest,
    service: LeadService = Depends(get_lead_service),
):
    interaction = service.add_interaction(
        AddInteractionCommand(
            lead_id=lead_id,
            channel=request.channel,
            direction=request.direction,
            kind=request.kind,
            content=request.content,
            subject=request.subject,
            sentiment=request.sentiment,
            occurred_at=request.occurred_at,
            metadata=request.metadata,
        )
    )
    return InteractionResponse.model_validate(interaction)


@router.post("/{lead_id}/score", response_model=LeadScoreResponse)
def refresh_score(lead_id: UUID, service: LeadService = Depends(get_lead_service)):
    lead = service.recalculate_score(lead_id)
    return LeadScoreResponse(
        lead=LeadResponse.model_validate(lead),
        score=lead.score,
        score_reasoning=lead.score_reasoning,
        recommended_next_step=lead.recommended_next_step,
    )


@router.post("/{lead_id}/recommendation", response_model=MessageRecommendationResponse)
def recommend_message(
    lead_id: UUID,
    use_llm: bool = Query(default=False),
    service: LeadService = Depends(get_lead_service),
):
    recommendation = service.recommend_message(lead_id, use_llm=use_llm)
    return MessageRecommendationResponse.model_validate(recommendation)
