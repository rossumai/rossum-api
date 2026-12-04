from __future__ import annotations

from typing import TYPE_CHECKING

from rossum_api.types import UNSET

if TYPE_CHECKING:
    from typing import Any


def omit_unset(**fields: Any) -> dict[str, Any]:
    """Build a request payload from the passed fields, leaving out the ones that are ``UNSET``."""
    return {key: value for key, value in fields.items() if value is not UNSET}


def omit_none(**fields: Any) -> dict[str, Any]:
    """Build a request payload from the passed fields, leaving out the ones that are ``None``.

    Use for fields where ``None`` and leaving the field out mean the same to the API. Use
    :func:`omit_unset` instead when an explicit ``None`` must be sent (e.g. to clear a field).
    """
    return {key: value for key, value in fields.items() if value is not None}
