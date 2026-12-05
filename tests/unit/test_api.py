"""Contract tests for the first backend-free authoring slice."""

import pytest
from pydantic import ValidationError

from common_geometry import Assembly, Extrude, Line, Sheet, Sphere
from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import Definition, Instance


def test_mixed_units_are_resolved_at_construction() -> None:
    """Resolve mixed authored units without losing their physical meaning."""
    edge = Line((0, 0), (2 * u.inch, 30 * u.mm), id="mixed")

    end = edge.parameters["end"]
    assert end[0].to(u.mm).magnitude == pytest.approx(50.8)
    assert end[1].to(u.mm).magnitude == pytest.approx(30)


def test_bare_nonzero_length_requires_unit_context() -> None:
    """Reject ambiguous dimensional values without a unit context."""
    with pytest.raises(InvalidGeometryError, match="explicit units"):
        Sphere(radius=2, id="invalid")


def test_definition_reuse_has_distinct_occurrence_identity() -> None:
    """Keep definition identity separate from occurrence identity."""
    ball = Sphere(radius=1 * u.cm, id="ball")
    ball2 = ball.instance(id="ball2", position=(3 * u.cm, 0, 0))
    model = Assembly(id="model", children=[ball, ball2])

    implicit = model.children[0]
    assert isinstance(implicit, Instance)
    assert implicit.id == "model:ball"
    assert implicit.tag == "ball"
    assert implicit.definition is ball
    occurrence = model.children[1]
    assert isinstance(occurrence, Instance)
    assert occurrence.id == "ball2"
    assert occurrence.tag == "ball2"
    assert occurrence.definition is ball
    expected_translation_cm = 3
    assert occurrence.transform.translation[0].to(u.cm).magnitude == expected_translation_cm


def test_sheet_and_extrude_retain_explicit_inputs() -> None:
    """Retain source definitions in operation input records."""
    edges = (
        Line((0, 0), (1, 0), units=u.mm, id="bottom"),
        Line((1, 0), (1, 1), units=u.mm, id="right"),
        Line((1, 1), (0, 1), units=u.mm, id="top"),
        Line((0, 1), (0, 0), units=u.mm, id="left"),
    )
    profile = Sheet(boundary=edges, id="profile")
    solid = Extrude(profile, distance=1 * u.mm, id="solid")

    assert profile.inputs == edges
    assert solid.inputs == (profile,)


def test_pydantic_rejects_unknown_definition_fields() -> None:
    """Reject fields outside the versioned definition schema."""
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        Definition.model_validate({"id": "line", "operation": "line", "unexpected": True})


def test_pydantic_validates_schema_version() -> None:
    """Reject non-positive schema versions before persistence."""
    with pytest.raises(ValidationError, match="greater than or equal to 1"):
        Definition(id="line", operation="line", schema_version=0)
