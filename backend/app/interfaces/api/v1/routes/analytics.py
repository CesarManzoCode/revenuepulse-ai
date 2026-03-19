from __future__ import annotations

from fastapi import APIRouter, Depends

from app.interfaces.api.deps import get_analytics_service
from app.interfaces.api.v1.schemas import (
    LifecycleMetricsResponse,
    OverviewResponse,
    RevenueAttributionResponse,
)
from app.use_cases.analytics_use_cases import AnalyticsService


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=OverviewResponse)
def overview(service: AnalyticsService = Depends(get_analytics_service)):
    return OverviewResponse.model_validate(
        service.get_overview(),
        from_attributes=True,
    )


@router.get("/revenue-attribution", response_model=list[RevenueAttributionResponse])
def revenue_attribution(service: AnalyticsService = Depends(get_analytics_service)):
    return [
        RevenueAttributionResponse.model_validate(
            item,
            from_attributes=True,
        )
        for item in service.get_revenue_attribution()
    ]


@router.get("/lifecycle", response_model=LifecycleMetricsResponse)
def lifecycle(service: AnalyticsService = Depends(get_analytics_service)):
    return LifecycleMetricsResponse.model_validate(
        service.get_lifecycle_metrics(),
        from_attributes=True,
    )
