"""Portable persistence, coordinate, mesh, and selection declaration contracts."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from common_geometry.coordinates import CoordinateChart, Frame
from common_geometry.meshing import MeshArtifact, MeshSpecification
from common_geometry.persistence import Manifest
from common_geometry.topology import Cardinality, SemanticSelection

if TYPE_CHECKING:
    from pathlib import Path


def test_manifest_round_trip() -> None:
    """Round-trip versioned portable data with provenance and custom units."""
    manifest = Manifest(
        root_id="root",
        definitions=({"id": "root", "operation": "custom"},),
        custom_units=("widget = 2 * mm",),
        provenance={"source": "test"},
    )
    assert Manifest.model_validate_json(manifest.model_dump_json()) == manifest
    assert manifest.format_version == 1
    with pytest.raises(ValidationError, match="frozen"):
        manifest.root_id = "other"


@pytest.mark.parametrize("extra", [{"format_version": 0}, {"unknown": True}, {"root_id": 12}])
def test_manifest_schema(extra: dict[str, object]) -> None:
    """Reject invalid versions, primitive types, and unknown envelope fields."""
    with pytest.raises(ValidationError):
        Manifest.model_validate({"root_id": "root", "definitions": (), **extra})


def test_declaration_defaults_and_immutability(tmp_path: Path) -> None:
    """Keep optional subsystem declarations usable without native meshing or viewers."""
    frame = Frame(id="world")
    assert frame.chart == CoordinateChart.XYZ
    assert all(coordinate.magnitude == 0 for coordinate in frame.origin)
    selection = SemanticSelection(id="surface", source_id="part", expression="faces")
    assert selection.expected == Cardinality.ONE
    specification = MeshSpecification(region_ids=("part",))
    assert specification.conformal
    assert specification.global_size is None
    artifact = MeshArtifact(path=tmp_path / "part.msh", semantic_entities={"part": (1, 2)})
    assert artifact.semantic_entities["part"] == (1, 2)
    with pytest.raises(FrozenInstanceError):
        frame.id = "changed"
