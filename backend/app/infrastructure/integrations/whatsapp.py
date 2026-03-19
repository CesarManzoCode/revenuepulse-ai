from __future__ import annotations

import logging
import uuid

import httpx

from app.core.config import get_settings


logger = logging.getLogger("app.integrations.whatsapp")
settings = get_settings()


class TwilioLikeWhatsAppGateway:
    """WhatsApp gateway that can run in mocked or live HTTP mode."""

    def send_message(self, phone: str, body: str, metadata: dict | None = None) -> dict:
        payload = {"to": phone, "body": body, "metadata": metadata or {}}

        if not settings.whatsapp_api_base_url:
            response = {"provider": "mock-whatsapp", "message_id": str(uuid.uuid4()), "status": "queued"}
            logger.info("mock_whatsapp_send", extra={"payload": payload, "response": response})
            return response

        headers = {"Authorization": f"Bearer {settings.whatsapp_api_key or ''}"}
        with httpx.Client(timeout=10.0) as client:
            result = client.post(f"{settings.whatsapp_api_base_url}/messages", json=payload, headers=headers)
            result.raise_for_status()
            data = result.json()
            logger.info("live_whatsapp_send", extra={"payload": payload, "response": data})
            return data
