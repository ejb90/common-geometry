"""Top-level manifest record; codecs and migrations arrive in Stage 2."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from common_geometry.model import FrozenModel

FORMAT_VERSION = 1


class Manifest(FrozenModel):
    """Envelope for serialized recipes and reproducibility information.

    Pydantic rejects unknown fields and invalid primitive types before a manifest reaches a
    migration or codec. Quantity and custom-unit codecs remain part of the Stage 2 work.
    """

    root_id: str
    definitions: tuple[dict[str, Any], ...]
    format_version: int = Field(default=FORMAT_VERSION, ge=1)
    custom_units: tuple[str, ...] = ()
    provenance: dict[str, str] = Field(default_factory=dict)
