from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

from rossum_api.domain_logic.payloads import omit_unset
from rossum_api.models.integration_credential import IntegrationCredentialSecret

if TYPE_CHECKING:
    from typing import Any

    from rossum_api.models.integration_credential import IntegrationCredentialSecretPatch
    from rossum_api.types import Unset


def serialize_secret(
    secret: IntegrationCredentialSecret | IntegrationCredentialSecretPatch,
) -> dict[str, Any]:
    """Convert a full (dataclass) or partial (``TypedDict``) secret to a JSON-ready dict."""
    if isinstance(secret, IntegrationCredentialSecret):
        return dataclasses.asdict(secret)
    return {**secret}


def build_integration_credential_payload(
    *,
    secret: IntegrationCredentialSecret | IntegrationCredentialSecretPatch | Unset,
    **fields: Any,
) -> dict[str, Any]:
    """Build an integration credential payload, leaving out ``UNSET`` fields.

    ``secret`` may itself be ``UNSET``, in which case it is left out too.
    """
    payload = omit_unset(secret=secret, **fields)
    if "secret" in payload:
        payload["secret"] = serialize_secret(payload["secret"])
    return payload
