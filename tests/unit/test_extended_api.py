"""Backend-free tests for the expanded authoring surface."""

import pytest

from common_geometry import Box, Circle, Cone, Difference, Polygon, Rotate, Scale
from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError

_TRIANGLE_VERTEX_COUNT = 3


def test_primitives_capture_validated_dimensions() -> None:
    """Store validated lengths while retaining authored units."""
    box = Box(length=1, width=2, height=3, units=u.cm, id="box")
    cone = Cone(
        bottom_radius=4 * u.mm,
        top_radius=0,
        height=1 * u.cm,
        id="cone",
    )

    assert box.parameters["height"].to(u.mm).magnitude == pytest.approx(30)
    assert cone.parameters["top_radius"].to(u.mm).magnitude == 0


def test_polygon_and_rotation_capture_portable_parameters() -> None:
    """Represent vertices and angular quantities without backend objects."""
    triangle = Polygon([(0, 0), (1, 0), (0, 1)], units=u.mm, id="triangle")
    rotated = Rotate(triangle, angle=0.5 * u.radian, axis=(0, 0, 1), id="rotated")

    assert len(triangle.parameters["points"]) == _TRIANGLE_VERTEX_COUNT
    assert rotated.parameters["angle"].to(u.radian).magnitude == pytest.approx(0.5)


def test_invalid_operations_fail_during_authoring() -> None:
    """Reject malformed dimensions, factors, and Boolean arity early."""
    circle = Circle(radius=1 * u.mm, id="circle")
    with pytest.raises(InvalidGeometryError, match="positive"):
        Scale(circle, factor=0, id="invalid-scale")
    with pytest.raises(InvalidGeometryError, match="at least one tool"):
        Difference(circle, id="invalid-difference")
    with pytest.raises(InvalidGeometryError, match="at least three"):
        Polygon([(0, 0), (1, 0)], units=u.mm, id="invalid-polygon")
