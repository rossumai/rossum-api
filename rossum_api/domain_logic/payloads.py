from __future__ import annotations

from typing import TYPE_CHECKING

from rossum_api.types import UNSET

if TYPE_CHECKING:
    from typing import Any


def omit_unset(**fields: Any) -> dict[str, Any]:
    """Build a request payload from the passed fields, leaving out the ones that are ``UNSET``."""
    return {key: value for key, value in fields.items() if value is not UNSET}
