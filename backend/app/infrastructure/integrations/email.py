from __future__ import annotations

import logging
import uuid

import httpx

from app.core.config import get_settings


logger = logging.getLogger("app.integrations.email")
settings = get_settings()


class SendGridLikeEmailGateway:
    """Email gateway that supports mocked or live HTTP delivery."""

    def send_email(self, to_email: str, subject: str, body: str, metadata: dict | None = None) -> dict:
        payload = {"to": to_email, "subject": subject, "body": body, "metadata": metadata or {}}

        if not settings.email_api_base_url:
            response = {"provider": "mock-email", "message_id": str(uuid.uuid4()), "status": "accepted"}
            logger.info("mock_email_send", extra={"payload": payload, "response": response})
            return response

        headers = {"Authorization": f"Bearer {settings.email_api_key or ''}"}
        with httpx.Client(timeout=10.0) as client:
            result = client.post(f"{settings.email_api_base_url}/send", json=payload, headers=headers)
            result.raise_for_status()
            data = result.json()
            logger.info("live_email_send", extra={"payload": payload, "response": data})
            return data
