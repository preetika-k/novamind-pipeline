"""Mock CRM implementation with realistic logging and simulated metrics."""

from __future__ import annotations

import logging
import random
import uuid
from typing import List

from .base import CRMBase

log = logging.getLogger("novamind.crm.mock")


class MockCRM(CRMBase):
    def __init__(self):
        self._contacts: dict[str, str] = {}
        self._emails: dict[str, dict] = {}
        log.info("[MockCRM] Initialized mock CRM backend")

    async def create_or_update_contact(self, email: str, first_name: str, last_name: str, persona: str) -> str:
        if email in self._contacts:
            crm_id = self._contacts[email]
            log.info(f"[MockCRM] Updated contact {email} (CRM ID: {crm_id}, persona: {persona})")
        else:
            crm_id = f"mock-contact-{uuid.uuid4().hex[:8]}"
            self._contacts[email] = crm_id
            log.info(f"[MockCRM] Created contact {email} (CRM ID: {crm_id}, persona: {persona})")

        # Log the realistic payload structure
        log.debug(
            f"[MockCRM] POST /contacts/v1/contact — payload: "
            f'{{"email": "{email}", "firstname": "{first_name}", "lastname": "{last_name}", '
            f'"persona": "{persona}"}}'
        )
        return crm_id

    async def send_newsletter(self, persona: str, subject: str, body: str, contacts: list[dict]) -> str:
        email_id = f"mock-email-{uuid.uuid4().hex[:8]}"
        recipient_count = len(contacts)

        self._emails[email_id] = {
            "persona": persona,
            "subject": subject,
            "recipients": recipient_count,
            "status": "sent",
        }

        log.info(
            f"[MockCRM] Sent newsletter '{subject}' to {recipient_count} "
            f"{persona} contacts (Email ID: {email_id})"
        )
        log.debug(
            f"[MockCRM] POST /marketing-emails/v1/emails — payload: "
            f'{{"name": "{subject}", "subject": "{subject}", '
            f'"body": "<html>...</html>", "contactListId": "list-{persona}"}}'
        )
        return email_id

    async def log_campaign(self, campaign_data: dict) -> str:
        campaign_id = f"mock-campaign-{uuid.uuid4().hex[:8]}"
        log.info(
            f"[MockCRM] Logged campaign '{campaign_data.get('blog_title', 'N/A')}' "
            f"(Campaign ID: {campaign_id})"
        )
        log.debug(
            f"[MockCRM] POST /campaigns/v1/campaigns — payload: {campaign_data}"
        )
        return campaign_id

    async def get_email_analytics(self, crm_email_id: str) -> dict:
        sends = random.randint(80, 150)
        open_rate = round(random.uniform(0.15, 0.55), 4)
        click_rate = round(random.uniform(0.02, 0.18), 4)
        unsub_rate = round(random.uniform(0.001, 0.02), 4)

        opens = int(sends * open_rate)
        clicks = int(sends * click_rate)
        unsubscribes = max(0, int(sends * unsub_rate))

        metrics = {
            "sends": sends,
            "opens": opens,
            "clicks": clicks,
            "unsubscribes": unsubscribes,
            "open_rate": round(open_rate * 100, 2),
            "click_rate": round(click_rate * 100, 2),
            "unsubscribe_rate": round(unsub_rate * 100, 2),
        }

        log.info(
            f"[MockCRM] Analytics for {crm_email_id}: "
            f"{metrics['open_rate']}% opens, {metrics['click_rate']}% clicks"
        )
        return metrics
