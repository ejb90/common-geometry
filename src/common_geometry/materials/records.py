"""Minimal unit-aware material record."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from common_geometry.parameters.units import Quantity


@dataclass(frozen=True, slots=True)
class MaterialDefinition:
    """A project material with provenance kept separate from appearance."""

    id: str
    properties: Mapping[str, Quantity] = field(default_factory=dict)
    source_uri: str | None = None
    source_version: str | None = None
    name: str | None = None
