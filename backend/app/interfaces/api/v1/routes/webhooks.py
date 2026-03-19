from __future__ import annotations

from fastapi import APIRouter, Depends

from app.interfaces.api.deps import get_lead_service
from app.interfaces.api.v1.schemas import EmailWebhookRequest, LeadResponse, WhatsAppWebhookRequest
from app.use_cases.lead_use_cases import LeadService


router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/whatsapp", response_model=LeadResponse, status_code=202)
def whatsapp_webhook(request: WhatsAppWebhookRequest, service: LeadService = Depends(get_lead_service)):
    lead = service.ingest_whatsapp_webhook(
        sender_name=request.sender_name,
        phone=request.phone,
        company_name=request.company_name,
        message=request.message,
        campaign_slug=request.campaign_slug,
        metadata=request.metadata,
    )
    return LeadResponse.model_validate(lead)


@router.post("/email", response_model=LeadResponse, status_code=202)
def email_webhook(request: EmailWebhookRequest, service: LeadService = Depends(get_lead_service)):
    lead = service.ingest_email_webhook(
        full_name=request.full_name,
        email=request.email,
        phone=request.phone,
        company_name=request.company_name,
        subject=request.subject,
        body=request.body,
        campaign_slug=request.campaign_slug,
        metadata=request.metadata,
    )
    return LeadResponse.model_validate(lead)
