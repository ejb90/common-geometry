"""Metadata portability checks."""

from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from common_geometry import Sphere
from common_geometry import units as u

if TYPE_CHECKING:
    from common_geometry.metadata import JsonValue


def test_metadata_is_copied_and_read_only() -> None:
    """Copy metadata into an immutable top-level mapping."""
    source = {"solver:boundary": "wall"}
    sphere = Sphere(radius=1 * u.mm, id="sphere", metadata=source)
    source["solver:boundary"] = "changed"

    assert sphere.metadata["solver:boundary"] == "wall"
    mutable_view = cast("dict[str, JsonValue]", sphere.metadata)
    with pytest.raises(TypeError):
        mutable_view["new"] = "value"


def test_non_json_metadata_is_rejected() -> None:
    """Reject metadata values that cannot be serialized as JSON."""
    invalid_json = cast("JsonValue", object())
    with pytest.raises(ValidationError, match="JSON-compatible"):
        Sphere(radius=1 * u.mm, id="sphere", metadata={"bad": invalid_json})
