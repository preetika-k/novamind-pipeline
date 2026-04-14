"""CRM integrations for NovaMind pipeline."""

import os
from .base import CRMBase
from .mock import MockCRM
from .hubspot import HubSpotCRM


def get_crm() -> CRMBase:
    """Return the appropriate CRM backend based on CRM_MODE env var."""
    mode = os.environ.get("CRM_MODE", "mock").lower()
    if mode == "hubspot":
        api_key = os.environ.get("HUBSPOT_API_KEY")
        if not api_key:
            raise ValueError("HUBSPOT_API_KEY is required when CRM_MODE=hubspot")
        return HubSpotCRM(api_key)
    return MockCRM()
