from __future__ import annotations

import logging

import httpx

from app.core.config import get_settings


logger = logging.getLogger("app.integrations.llm")
settings = get_settings()


class OptionalLLMRecommendationProvider:
    """Optional adapter for message refinement with graceful local fallback."""

    def refine_message(self, prompt: str, context: dict) -> str:
        draft = context["body"]
        if not settings.enable_llm_recommendations or not settings.llm_api_base_url:
            logger.info("llm_refinement_skipped", extra={"reason": "disabled_or_missing_endpoint"})
            return draft

        payload = {"prompt": prompt, "context": context}
        headers = {"Authorization": f"Bearer {settings.llm_api_key or ''}"}
        with httpx.Client(timeout=20.0) as client:
            result = client.post(f"{settings.llm_api_base_url}/generate", json=payload, headers=headers)
            result.raise_for_status()
            data = result.json()
            logger.info("llm_refinement_success", extra={"provider_response": data})
            return data.get("text", draft)
