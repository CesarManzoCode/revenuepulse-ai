from __future__ import annotations

from fastapi import APIRouter, Depends

from app.interfaces.api.deps import get_lead_service
from app.interfaces.api.v1.schemas import SaleCreateRequest, SaleResponse
from app.use_cases.dto import CreateSaleCommand
from app.use_cases.lead_use_cases import LeadService


router = APIRouter(prefix="/sales", tags=["Sales"])


@router.post("", response_model=SaleResponse, status_code=201)
def create_sale(request: SaleCreateRequest, service: LeadService = Depends(get_lead_service)):
    sale = service.create_sale(
        CreateSaleCommand(
            lead_id=request.lead_id,
            amount=request.amount,
            currency=request.currency,
            stage=request.stage,
            campaign_id=request.campaign_id,
            closed_at=request.closed_at,
            metadata=request.metadata,
        )
    )
    return SaleResponse.model_validate(sale)
