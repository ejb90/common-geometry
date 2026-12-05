"""Validation for portable, namespaced metadata."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, TypeAlias

from common_geometry.exceptions import InvalidGeometryError

if TYPE_CHECKING:
    from collections.abc import Mapping

JsonScalar: TypeAlias = str | int | float | bool | None
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]


def validate_metadata(metadata: Mapping[str, JsonValue]) -> dict[str, JsonValue]:
    """Copy metadata after checking its portable JSON representation.

    Args:
        metadata: Namespaced semantic metadata to validate.

    Returns:
        A shallow copy that callers may safely freeze or serialize.

    Raises:
        InvalidGeometryError: If a value is not JSON-compatible or contains a non-finite
            floating-point number.
    """
    result = dict(metadata)
    try:
        json.dumps(result, allow_nan=False)
    except (TypeError, ValueError) as error:
        message = "metadata must be JSON-compatible and contain finite numbers"
        raise InvalidGeometryError(message) from error
    return result
