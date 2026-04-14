"""HubSpot CRM integration using the HubSpot API v3."""

from __future__ import annotations

import logging
from typing import List

import httpx

from .base import CRMBase

log = logging.getLogger("novamind.crm.hubspot")

BASE_URL = "https://api.hubapi.com"


class HubSpotCRM(CRMBase):
    def __init__(self, api_key: str):
        self._api_key = api_key
        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        log.info("[HubSpot] Initialized HubSpot CRM backend")

    async def create_or_update_contact(self, email: str, first_name: str, last_name: str, persona: str) -> str:
        """Create or update a contact using HubSpot Contacts API v3."""
        async with httpx.AsyncClient() as client:
            # Search for existing contact
            search_payload = {
                "filterGroups": [
                    {
                        "filters": [
                            {"propertyName": "email", "operator": "EQ", "value": email}
                        ]
                    }
                ]
            }
            search_resp = await client.post(
                f"{BASE_URL}/crm/v3/objects/contacts/search",
                headers=self._headers,
                json=search_payload,
            )

            properties = {
                "email": email,
                "firstname": first_name,
                "lastname": last_name,
                "novamind_persona": persona,
            }

            if search_resp.status_code == 200 and search_resp.json().get("total", 0) > 0:
                contact_id = search_resp.json()["results"][0]["id"]
                resp = await client.patch(
                    f"{BASE_URL}/crm/v3/objects/contacts/{contact_id}",
                    headers=self._headers,
                    json={"properties": properties},
                )
                log.info(f"[HubSpot] Updated contact {email} (ID: {contact_id})")
            else:
                resp = await client.post(
                    f"{BASE_URL}/crm/v3/objects/contacts",
                    headers=self._headers,
                    json={"properties": properties},
                )
                if resp.status_code == 201:
                    contact_id = resp.json()["id"]
                    log.info(f"[HubSpot] Created contact {email} (ID: {contact_id})")
                else:
                    log.error(f"[HubSpot] Failed to create contact {email}: {resp.text}")
                    contact_id = f"error-{resp.status_code}"

            return contact_id

    async def send_newsletter(self, persona: str, subject: str, body: str, contacts: list[dict]) -> str:
        """Create and send a marketing email via HubSpot Marketing Email API."""
        async with httpx.AsyncClient() as client:
            # Create the marketing email
            email_payload = {
                "name": f"NovaMind Newsletter - {subject}",
                "subject": subject,
                "body": {
                    "value": f"<html><body>{body}</body></html>",
                    "type": "HTML",
                },
                "from": {"email": "newsletter@novamind.ai", "name": "NovaMind"},
                "replyTo": "hello@novamind.ai",
            }

            resp = await client.post(
                f"{BASE_URL}/marketing/v3/emails",
                headers=self._headers,
                json=email_payload,
            )

            if resp.status_code in (200, 201):
                email_id = resp.json().get("id", "unknown")
                log.info(f"[HubSpot] Created marketing email (ID: {email_id}) for {persona}")
            else:
                email_id = f"hs-email-fallback-{persona}"
                log.warning(
                    f"[HubSpot] Marketing email API returned {resp.status_code}. "
                    f"Using fallback ID: {email_id}. Response: {resp.text[:200]}"
                )

            return str(email_id)

    async def log_campaign(self, campaign_data: dict) -> str:
        """Log campaign as a HubSpot note/engagement."""
        async with httpx.AsyncClient() as client:
            note_payload = {
                "properties": {
                    "hs_note_body": (
                        f"NovaMind Campaign: {campaign_data.get('blog_title', 'N/A')}\n"
                        f"Topic: {campaign_data.get('topic', 'N/A')}\n"
                        f"Sent: {campaign_data.get('sent_at', 'N/A')}\n"
                        f"Newsletters: {campaign_data.get('newsletter_count', 0)}"
                    ),
                    "hs_timestamp": campaign_data.get("sent_at", ""),
                }
            }

            resp = await client.post(
                f"{BASE_URL}/crm/v3/objects/notes",
                headers=self._headers,
                json=note_payload,
            )

            if resp.status_code in (200, 201):
                note_id = resp.json().get("id", "unknown")
                log.info(f"[HubSpot] Logged campaign note (ID: {note_id})")
            else:
                note_id = f"hs-note-fallback"
                log.warning(f"[HubSpot] Note API returned {resp.status_code}: {resp.text[:200]}")

            return str(note_id)

    async def get_email_analytics(self, crm_email_id: str) -> dict:
        """Fetch email statistics from HubSpot."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{BASE_URL}/marketing/v3/emails/{crm_email_id}/statistics",
                headers=self._headers,
            )

            if resp.status_code == 200:
                data = resp.json()
                counters = data.get("counters", {})
                sends = counters.get("sent", 1)
                opens = counters.get("open", 0)
                clicks = counters.get("click", 0)
                unsubs = counters.get("unsubscribed", 0)

                return {
                    "sends": sends,
                    "opens": opens,
                    "clicks": clicks,
                    "unsubscribes": unsubs,
                    "open_rate": round((opens / max(sends, 1)) * 100, 2),
                    "click_rate": round((clicks / max(sends, 1)) * 100, 2),
                    "unsubscribe_rate": round((unsubs / max(sends, 1)) * 100, 2),
                }
            else:
                log.warning(
                    f"[HubSpot] Could not fetch analytics for {crm_email_id}: {resp.status_code}"
                )
                # Return empty metrics rather than failing
                return {
                    "sends": 0, "opens": 0, "clicks": 0, "unsubscribes": 0,
                    "open_rate": 0.0, "click_rate": 0.0, "unsubscribe_rate": 0.0,
                }
