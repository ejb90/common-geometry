"""Analytical checks of native geometry, transformations, and kernel error boundaries."""

from __future__ import annotations

from math import pi
from typing import TYPE_CHECKING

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
    Rotate,
    Scale,
    Sheet,
    Sphere,
    Torus,
    Translate,
    Union,
)
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.backends.build123d import evaluate
from common_geometry.exceptions import BackendEvaluationError, InvalidGeometryError
from common_geometry.model import Definition

if TYPE_CHECKING:
    from collections.abc import Callable

    from common_geometry.parameters.units import Unit

pytestmark = pytest.mark.cad


@pytest.mark.parametrize("unit", [u.mm, u.cm, u.inch])
@pytest.mark.parametrize(
    ("recipe", "expected"),
    [
        (Box(length=2, width=3, height=4, units=u.mm, id="box"), 24),
        (Sphere(radius=2, units=u.mm, id="sphere"), 4 / 3 * pi * 8),
        (Cylinder(radius=2, height=3, units=u.mm, id="cylinder"), 12 * pi),
        (Cone(bottom_radius=2, top_radius=0, height=3, units=u.mm, id="cone"), 4 * pi),
        (Cone(bottom_radius=2, top_radius=1, height=3, units=u.mm, id="frustum"), 7 * pi),
        (Torus(major_radius=4, minor_radius=1, units=u.mm, id="torus"), 8 * pi**2),
    ],
    ids=["box", "sphere", "cylinder", "cone", "frustum", "torus"],
)
def test_solid_analytical_volumes(recipe: Definition, expected: float, unit: Unit) -> None:
    """Measure every solid primitive against its analytical volume in multiple authored units."""
    converted = Definition(
        id=recipe.id,
        operation=recipe.operation,
        parameters={key: value.to(unit) for key, value in recipe.parameters.items()},
    )
    result = evaluate(converted)
    assert result.native.is_valid
    assert result.native.volume == pytest.approx(expected)
    (measured,) = result.objects
    assert measured.volume is not None
    assert measured.volume.to(u.mm**3).magnitude == pytest.approx(expected)
    assert measured.surface_area is not None
    assert measured.surface_area.to(u.mm**2).magnitude == pytest.approx(result.native.area)
    assert converted.parameters == recipe.parameters


@pytest.mark.parametrize(
    ("profile", "area"),
    [
        (Circle(radius=2, units=u.mm, id="circle"), 4 * pi),
        (Ellipse(x_radius=2, y_radius=3, units=u.mm, id="ellipse"), 6 * pi),
        (Rectangle(width=2, height=3, units=u.mm, id="rectangle"), 6),
        (Polygon([(0, 0), (4, 0), (0, 3)], units=u.mm, id="triangle"), 6),
    ],
)
@pytest.mark.parametrize("distance", [-3, 3])
def test_profile_area_and_signed_extrusion(profile: Definition, area: float, distance: int) -> None:
    """Check profile areas and verify signed extrusions occupy the expected z interval."""
    assert evaluate(profile).native.area == pytest.approx(area)
    native = evaluate(Extrude(profile, distance=distance, units=u.mm, id="extruded")).native
    assert native.volume == pytest.approx(area * abs(distance))
    assert pytest.approx(min(0, distance), abs=1e-7) == native.bounding_box().min.Z
    assert pytest.approx(max(0, distance), abs=1e-7) == native.bounding_box().max.Z


def test_transform_geometry_and_source_immutability() -> None:
    """Use non-origin planes and axes to detect incorrect transform order or lost origins."""
    source = Translate(
        Box(length=2, width=4, height=6, units=u.mm, id="box"), (5, 0, 0), units=u.mm, id="source"
    )
    rotated = evaluate(Rotate(source, angle=90, origin=(1, 0, 0), units=u.mm, id="rotated")).native
    mirrored = evaluate(Mirror(source, origin=(1, 0, 0), units=u.mm, id="mirrored")).native
    scaled = evaluate(Scale(source, factor=2, id="scaled")).native
    assert tuple(rotated.bounding_box().center()) == pytest.approx((1, 4, 0))
    assert tuple(mirrored.bounding_box().center()) == pytest.approx((-3, 0, 0))
    assert scaled.volume == pytest.approx(48 * 8)
    assert tuple(scaled.bounding_box().center()) == pytest.approx((10, 0, 0))
    assert tuple(evaluate(source).native.bounding_box().center()) == pytest.approx((5, 0, 0))


@pytest.mark.parametrize(
    ("operation", "volume"), [(Union, 48), (Intersection, 16), (Difference, 16)]
)
def test_overlapping_boolean_volumes(operation: Callable[..., Definition], volume: float) -> None:
    """Compare Boolean results with the known overlap of two offset boxes."""
    left = Box(length=2, width=4, height=4, units=u.mm, id="left")
    right = Translate(left, (1, 0, 0), units=u.mm, id="right")
    result = evaluate(operation(left, right, id="result"))
    assert result.native.volume == pytest.approx(volume)
    assert set(result.topology) == {"left", "right", "result"}
    assert len(result.objects) == 1


def test_line_length_in_three_dimensions() -> None:
    """Resolve mixed-unit coordinates and retain edge measurements without invented solid volume."""
    result = evaluate(Line((0, 0, 0), (3 * u.mm, 0.4 * u.cm, 0), id="edge"))
    assert result.native.length == pytest.approx(5)
    assert result.objects[0].volume is None


def test_annular_sheet_volume() -> None:
    """Subtract an inner circular wire from a filled outer boundary."""
    sheet = Sheet(
        boundary=[Circle(radius=3, units=u.mm, id="outer")],
        holes=[Circle(radius=1, units=u.mm, id="inner")],
        id="annulus",
    )
    assert evaluate(sheet).native.area == pytest.approx(8 * pi)
    assert evaluate(
        Extrude(sheet, distance=2, units=u.mm, id="solid")
    ).native.volume == pytest.approx(16 * pi)


def test_sheet_from_line_loop() -> None:
    """Combine connected outer edges into a filled planar region."""
    vertices = [(0, 0), (3, 0), (3, 2), (0, 2)]
    edges = [
        Line(start, end, units=u.mm, id=f"edge-{index}")
        for index, (start, end) in enumerate(
            zip(vertices, vertices[1:] + vertices[:1], strict=True)
        )
    ]
    assert evaluate(Sheet(boundary=edges, id="sheet")).native.area == pytest.approx(6)


def test_disconnected_sheet_boundary() -> None:
    """Raise a domain error for edges that cannot combine into one wire."""
    edges = [Line((0, 0), (1, 0), units=u.mm, id="a"), Line((2, 0), (3, 0), units=u.mm, id="b")]
    with pytest.raises(InvalidGeometryError, match="exactly one closed wire"):
        evaluate(Sheet(boundary=edges, id="invalid"))


def test_native_failures_are_wrapped(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep native errors as causes while adding root identity to the public error."""

    def fail(*_args: object, **_kwargs: object) -> None:
        message = "simulated kernel failure"
        raise RuntimeError(message)

    monkeypatch.setattr("common_geometry.backends.build123d.bd.Box", fail)
    with pytest.raises(BackendEvaluationError, match=r"broken.*simulated kernel failure") as error:
        Build123dBackend().evaluate(Box(length=1, width=1, height=1, units=u.mm, id="broken"))
    assert isinstance(error.value.__cause__, RuntimeError)


@pytest.mark.parametrize("operation", [Union, Intersection, Difference])
def test_multiple_boolean_operands(operation: Callable[..., Definition]) -> None:
    """Apply every operand when combining three overlapping solids."""
    base = Box(length=4, width=4, height=4, units=u.mm, id="base")
    left = Translate(base, (-2, 0, 0), units=u.mm, id="left")
    right = Translate(base, (1, 0, 0), units=u.mm, id="right")
    # The union spans x=-4..3, intersection spans x=-1..0, and the two cutters cover base.
    expected = {Union: 112, Intersection: 16, Difference: 0}[operation]
    result = evaluate(operation(base, left, right, id="combined"))
    assert result.native.volume == pytest.approx(expected)
