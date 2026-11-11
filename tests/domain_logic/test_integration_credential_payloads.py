from __future__ import annotations

from rossum_api.domain_logic.integration_credentials import (
    build_integration_credential_payload,
    serialize_secret,
)
from rossum_api.models.integration_credential import (
    CoupaSandOAuth2Secret,
    CoupaSandOAuth2SecretPatch,
    IntegrationCredentialKind,
)
from rossum_api.types import UNSET

SECRET = CoupaSandOAuth2Secret(
    client_id="a1b2c3d4",
    client_secret="s3cr3t",
    base_api_url="https://example.coupahost.com",
    scope="core.common.read",
)
SECRET_DICT = {
    "client_id": "a1b2c3d4",
    "client_secret": "s3cr3t",
    "base_api_url": "https://example.coupahost.com",
    "scope": "core.common.read",
}


def test_serialize_secret_dataclass():
    assert serialize_secret(SECRET) == SECRET_DICT


def test_serialize_secret_patch():
    patch: CoupaSandOAuth2SecretPatch = {"client_secret": "n3w"}
    assert serialize_secret(patch) == {"client_secret": "n3w"}


def test_build_payload_full():
    payload = build_integration_credential_payload(
        name="Coupa prod",
        type=IntegrationCredentialKind.COUPA_SAND_OAUTH2,
        secret=SECRET,
    )
    assert payload == {"name": "Coupa prod", "type": "coupa_sand_oauth2", "secret": SECRET_DICT}


def test_build_payload_all_unset():
    assert build_integration_credential_payload(name=UNSET, secret=UNSET) == {}
