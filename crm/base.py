"""Abstract base class for CRM integrations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List


class CRMBase(ABC):
    @abstractmethod
    async def create_or_update_contact(self, email: str, first_name: str, last_name: str, persona: str) -> str:
        """Create or update a contact in the CRM. Returns CRM contact ID."""
        ...

    @abstractmethod
    async def send_newsletter(self, persona: str, subject: str, body: str, contacts: list[dict]) -> str:
        """Send a newsletter to a list of contacts. Returns CRM email/campaign ID."""
        ...

    @abstractmethod
    async def log_campaign(self, campaign_data: dict) -> str:
        """Log a campaign event in the CRM. Returns CRM campaign ID."""
        ...

    @abstractmethod
    async def get_email_analytics(self, crm_email_id: str) -> dict:
        """Fetch analytics for a sent email. Returns metrics dict."""
        ...
