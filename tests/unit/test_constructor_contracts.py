"""Parameterized contracts for every primitive and operation constructor."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from common_geometry import (
    Box,
    Circle,
    Cone,
    Cylinder,
    Difference,
    Ellipse,
    Extrude,
    Intersection,
    Line,
    Mirror,
    Polygon,
    Rectangle,
    Revolve,
    Rotate,
    Scale,
    Section,
    Sheet,
    Sphere,
    Torus,
    Translate,
    Union,
)
from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError

if TYPE_CHECKING:
    from collections.abc import Callable

    from common_geometry.model import Definition

_MINIMUM_BOOLEAN_INPUTS = 2

_PRIMITIVES = [
    (Sphere, {"radius": 2}),
    (Circle, {"radius": 2}),
    (Ellipse, {"x_radius": 2, "y_radius": 3}),
    (Rectangle, {"width": 2, "height": 3}),
    (Box, {"length": 2, "width": 3, "height": 4}),
    (Cylinder, {"radius": 2, "height": 3}),
    (Cone, {"bottom_radius": 2, "top_radius": 1, "height": 3}),
    (Torus, {"major_radius": 4, "minor_radius": 1}),
]


@pytest.mark.parametrize(("constructor", "dimensions"), _PRIMITIVES)
def test_primitive_records(
    constructor: Callable[..., Definition], dimensions: dict[str, int]
) -> None:
    """Retain all dimensions, identity, and semantic metadata without native handles."""
    record = constructor(**dimensions, units=u.cm, id="part", metadata={"name": "Part"})
    assert record.id == "part"
    assert record.operation == constructor.__name__.lower()
    assert record.inputs == ()
    assert record.metadata == {"name": "Part"}
    for name, value in dimensions.items():
        assert record.parameters[name].to(u.mm).magnitude == pytest.approx(value * 10)


@pytest.mark.parametrize(
    ("constructor", "dimensions", "field"),
    [(ctor, dims, field) for ctor, dims in _PRIMITIVES for field in dims if field != "top_radius"],
)
@pytest.mark.parametrize("invalid", [0, -1])
def test_nonpositive_primitive_dimensions(
    constructor: Callable[..., Definition],
    dimensions: dict[str, int],
    field: str,
    invalid: int,
) -> None:
    """Validate each positive dimension independently, including secondary axes."""
    with pytest.raises(InvalidGeometryError, match="positive"):
        constructor(**{**dimensions, field: invalid}, units=u.mm, id="invalid")


@pytest.mark.parametrize("minor", [10 * u.mm, 2 * u.cm])
def test_torus_compares_physical_radii(minor: object) -> None:
    """Compare compatible radii after unit conversion."""
    with pytest.raises(InvalidGeometryError, match="smaller"):
        Torus(major_radius=1 * u.cm, minor_radius=minor, id="invalid")


def test_cone_negative_top_radius() -> None:
    """Allow a pointed cone but reject a negative tip radius."""
    with pytest.raises(InvalidGeometryError, match="non-negative"):
        Cone(bottom_radius=2, top_radius=-1, height=3, units=u.mm, id="invalid")


@pytest.mark.parametrize(
    ("start", "end", "message"),
    [((0,), (1, 0), "same embedding"), ((1 * u.cm,), (10 * u.mm,), "distinct")],
)
def test_invalid_lines(start: tuple[object, ...], end: tuple[object, ...], message: str) -> None:
    """Reject mismatched endpoints and physically coincident mixed-unit endpoints."""
    with pytest.raises(InvalidGeometryError, match=message):
        Line(start, end, units=u.mm, id="invalid")


def test_polygon_dimensions() -> None:
    """Reject inconsistent vertex dimensions."""
    with pytest.raises(InvalidGeometryError, match="same embedding"):
        Polygon([(0, 0), (1, 0, 0), (0, 1)], units=u.mm, id="invalid")


@pytest.mark.parametrize("holes", [False, True])
def test_sheet_rejects_noncurves(*, holes: bool) -> None:
    """Validate both outer boundaries and holes."""
    curve = Circle(radius=1, units=u.mm, id="curve")
    solid = Sphere(radius=2, units=u.mm, id="solid")
    with pytest.raises(InvalidGeometryError, match="curve definitions"):
        Sheet(boundary=[curve] if holes else [solid], holes=[solid] if holes else [], id="bad")


def test_empty_sheet() -> None:
    """Require an outer boundary before invoking a backend."""
    with pytest.raises(InvalidGeometryError, match="outer boundary"):
        Sheet(boundary=[], id="bad")


@pytest.mark.parametrize("distance", [-2, 2])
def test_signed_extrusions(distance: int) -> None:
    """Keep signed distances and source identity."""
    profile = Circle(radius=1, units=u.mm, id="profile")
    result = Extrude(profile, distance=distance, units=u.cm, id="solid")
    assert result.inputs[0] is profile
    assert result.parameters["distance"].to(u.mm).magnitude == pytest.approx(distance * 10)
    with pytest.raises(InvalidGeometryError, match="non-zero"):
        Extrude(profile, distance=0, id="bad")


@pytest.mark.parametrize("constructor", [Union, Intersection])
@pytest.mark.parametrize("count", [0, 1, 2, 3])
def test_boolean_arity(constructor: Callable[..., Definition], count: int) -> None:
    """Require two operands while preserving the order of larger Boolean recipes."""
    operands = tuple(Sphere(radius=1, units=u.mm, id=f"s{i}") for i in range(count))
    if count < _MINIMUM_BOOLEAN_INPUTS:
        with pytest.raises(InvalidGeometryError, match="at least two"):
            constructor(*operands, id="bad")
    else:
        assert constructor(*operands, id="boolean").inputs == operands


@pytest.mark.parametrize(
    ("constructor", "keyword"),
    [(Rotate, "axis"), (Revolve, "axis"), (Mirror, "normal"), (Section, "normal")],
)
@pytest.mark.parametrize("direction", [(0, 0, 0), (1, 0), (1, 0, "x"), (1 * u.mm, 0, 0)])
def test_invalid_directions(
    constructor: Callable[..., Definition], keyword: str, direction: tuple[object, ...]
) -> None:
    """Require a real, non-zero, three-dimensional direction for all plane and axis operations."""
    source = Circle(radius=1, units=u.mm, id="source")
    kwargs: dict[str, Any] = {keyword: direction}
    if constructor is Rotate:
        kwargs["angle"] = 90
    with pytest.raises(InvalidGeometryError):
        constructor(source, id="invalid", **kwargs)


def test_operation_inputs_and_metadata() -> None:
    """Preserve operation provenance and distinguish source metadata from result metadata."""
    source = Sphere(radius=1, units=u.mm, id="source", metadata={"source": True})
    operations = [
        Translate(source, (1, 2), units=u.mm, id="translated"),
        Rotate(source, angle=90, id="rotated"),
        Mirror(source, id="mirrored"),
        Scale(source, factor=2, id="scaled"),
        Section(source, id="section"),
        Revolve(source, id="revolved"),
    ]
    assert all(item.inputs == (source,) for item in operations)
    assert all(item.metadata == {} for item in operations)
    cut = Difference(source, *operations[:2], id="cut", metadata={"result": True})
    assert cut.inputs == (source, *operations[:2])
    assert cut.metadata == {"result": True}
    with pytest.raises(InvalidGeometryError, match="two or three"):
        Translate(source, (1,), units=u.mm, id="bad")
