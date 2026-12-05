"""Real-kernel tests for the build123d adapter."""

from math import pi

import pytest

from common_geometry import (
    Assembly,
    Box,
    Circle,
    Cylinder,
    Difference,
    Extrude,
    Rectangle,
    Revolve,
    Rotate,
    Scale,
    Section,
    Sheet,
    Translate,
    Union,
)
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.exceptions import UnsupportedCapabilityError
from common_geometry.model import Definition

pytestmark = pytest.mark.cad

_EXPECTED_ASSEMBLY_SOLIDS = 2


def test_primitives_boolean_and_unit_conversion() -> None:
    """Convert authored units and evaluate a centred cylindrical cut."""
    box = Box(length=1, width=1, height=1, units=u.cm, id="box")
    tool = Cylinder(radius=2, height=20, units=u.mm, id="tool")
    result = Build123dBackend().evaluate(Difference(box, tool, id="cut"))

    expected = 1000 - pi * 2**2 * 10
    assert result.native.volume == pytest.approx(expected)
    assert result.provenance["native_length_unit"] == "millimetre"
    assert set(result.topology) == {"box", "tool", "cut"}


def test_profile_extrusion_and_transformations() -> None:
    """Extrude a profile and preserve volume through rigid transforms."""
    profile = Rectangle(width=2, height=3, units=u.cm, id="profile")
    solid = Extrude(profile, distance=4 * u.mm, id="solid")
    moved = Translate(solid, (10, 20, 30), units=u.mm, id="moved")
    rotated = Rotate(moved, angle=90, axis=(0, 0, 1), id="rotated")
    result = Build123dBackend().evaluate(rotated).native

    assert result.volume == pytest.approx(2400)
    assert pytest.approx(32) == result.bounding_box().center().Z


def test_sheet_accepts_a_closed_profile() -> None:
    """Convert a filled circular boundary into an extrudable sheet."""
    boundary = Circle(radius=3 * u.mm, id="circle")
    sheet = Sheet(boundary=[boundary], id="sheet")
    result = Build123dBackend().evaluate(Extrude(sheet, distance=2 * u.mm, id="cylinder")).native

    assert result.volume == pytest.approx(18 * pi)


def test_scale_union_section_and_revolve() -> None:
    """Exercise uniform scale, fusion, planar sectioning, and revolution."""
    left = Translate(
        Box(length=2, width=2, height=2, units=u.mm, id="left"),
        (-1, 0, 0),
        units=u.mm,
        id="left-positioned",
    )
    right = Translate(
        Box(length=2, width=2, height=2, units=u.mm, id="right"),
        (1, 0, 0),
        units=u.mm,
        id="right-positioned",
    )
    fused = Union(left, right, id="fused")
    scaled = Scale(fused, factor=2, id="scaled")
    section = Build123dBackend().evaluate(Section(scaled, id="section")).native
    assert scaled.operation == "scale"
    assert section.area == pytest.approx(32)

    profile = Translate(
        Rectangle(width=2, height=2, units=u.mm, id="revolve-profile"),
        (2, 0, 0),
        units=u.mm,
        id="offset-profile",
    )
    revolved = Build123dBackend().evaluate(Revolve(profile, axis=(0, 1, 0), id="revolved")).native
    assert revolved.volume == pytest.approx(16 * pi)


def test_assembly_preserves_distinct_occurrences() -> None:
    """Evaluate reusable definitions and translated occurrences as a compound."""
    source = Box(length=1, width=1, height=1, units=u.mm, id="source")
    occurrence = source.instance(id="occurrence", position=(5 * u.mm, 0, 0))
    result = Build123dBackend().evaluate(Assembly(id="assembly", children=[source, occurrence]))

    assert len(result.native.solids()) == _EXPECTED_ASSEMBLY_SOLIDS
    assert "assembly/source" in result.topology
    assert pytest.approx(5) == result.topology["assembly/occurrence"][0].bounding_box().center().X


def test_nested_topology_paths_reference_world_placements() -> None:
    """Record reused nested occurrences at their composed world locations."""
    source = Box(length=1, width=1, height=1, units=u.mm, id="source")
    internal = source.instance(id="internal", tag="part", position=(5 * u.mm, 0, 0))
    module = Assembly(id="module", children=[internal])
    placed_module = module.instance(
        id="placed-module",
        tag="module-a",
        position=(100 * u.mm, 0, 0),
    )
    result = Build123dBackend().evaluate(Assembly(id="plant", children=[placed_module]))

    native = result.topology["plant/module-a/part"][0]
    assert pytest.approx(105) == native.bounding_box().center().X


def test_unsupported_operation_fails_explicitly() -> None:
    """Never silently approximate an operation outside declared capabilities."""
    unsupported = Definition(id="unknown", operation="fillet")
    with pytest.raises(UnsupportedCapabilityError, match="fillet"):
        Build123dBackend().evaluate(unsupported)
