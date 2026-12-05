"""Typed recipes for common build123d-compatible primitives."""

from __future__ import annotations

from typing import TYPE_CHECKING

from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import Definition
from common_geometry.parameters.units import Unit, as_length, as_point

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from common_geometry.metadata import JsonValue
    from common_geometry.parameters.units import Quantity

_MINIMUM_POLYGON_POINTS = 3


def _positive_length(value: object, *, units: Unit | None, name: str) -> Quantity:
    resolved = as_length(value, default_unit=units)
    if resolved.magnitude <= 0:
        message = f"{name} must be positive"
        raise InvalidGeometryError(message)
    return resolved


def Circle(
    *,
    radius: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a filled circular profile.

    Args:
        radius: Positive radius quantity, or a bare value interpreted through ``units``.
        id: Stable definition identifier.
        units: Unit applied to a bare radius.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable circular-profile definition.

    Raises:
        InvalidGeometryError: If the radius is not a positive length.

    Examples:
        >>> from common_geometry import Circle, units as u
        >>> profile = Circle(radius=4 * u.mm, id="profile")
        >>> profile.operation
        'circle'
    """
    return Definition(
        id=id,
        operation="circle",
        parameters={"radius": _positive_length(radius, units=units, name="circle radius")},
        metadata=metadata or {},
    )


def Ellipse(
    *,
    x_radius: object,
    y_radius: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a filled elliptical profile.

    Args:
        x_radius: Positive semi-axis parallel to the local x-axis.
        y_radius: Positive semi-axis parallel to the local y-axis.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable elliptical-profile definition.

    Raises:
        InvalidGeometryError: If either radius is not a positive length.
    """
    return Definition(
        id=id,
        operation="ellipse",
        parameters={
            "x_radius": _positive_length(x_radius, units=units, name="ellipse x radius"),
            "y_radius": _positive_length(y_radius, units=units, name="ellipse y radius"),
        },
        metadata=metadata or {},
    )


def Rectangle(
    *,
    width: object,
    height: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a centred rectangular profile.

    Args:
        width: Positive local x dimension.
        height: Positive local y dimension.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable rectangle definition.

    Raises:
        InvalidGeometryError: If either dimension is not a positive length.

    Examples:
        >>> from common_geometry import Rectangle, units as u
        >>> plate = Rectangle(width=30, height=20, units=u.mm, id="plate")
        >>> plate.parameters["width"].units == u.mm
        True
    """
    return Definition(
        id=id,
        operation="rectangle",
        parameters={
            "width": _positive_length(width, units=units, name="rectangle width"),
            "height": _positive_length(height, units=units, name="rectangle height"),
        },
        metadata=metadata or {},
    )


def Polygon(
    points: Sequence[tuple[object, ...]],
    *,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a filled planar polygon from three or more vertices.

    Args:
        points: Ordered two- or three-dimensional vertices.
        id: Stable definition identifier.
        units: Unit applied to bare coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable polygon definition.

    Raises:
        InvalidGeometryError: If fewer than three compatible vertices are supplied.
    """
    if len(points) < _MINIMUM_POLYGON_POINTS:
        message = "a polygon requires at least three points"
        raise InvalidGeometryError(message)
    resolved = tuple(as_point(point, default_unit=units) for point in points)
    dimensions = {len(point) for point in resolved}
    if len(dimensions) != 1:
        message = "polygon points must have the same embedding dimension"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="polygon",
        parameters={"points": resolved},
        metadata=metadata or {},
    )


def Box(
    *,
    length: object,
    width: object,
    height: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a box centred on the origin.

    Args:
        length: Positive local x dimension.
        width: Positive local y dimension.
        height: Positive local z dimension.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable box definition.

    Raises:
        InvalidGeometryError: If a dimension is not a positive length.
    """
    return Definition(
        id=id,
        operation="box",
        parameters={
            "length": _positive_length(length, units=units, name="box length"),
            "width": _positive_length(width, units=units, name="box width"),
            "height": _positive_length(height, units=units, name="box height"),
        },
        metadata=metadata or {},
    )


def Cylinder(
    *,
    radius: object,
    height: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a cylinder centred on the origin.

    Args:
        radius: Positive cylinder radius.
        height: Positive axial height.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable cylinder definition.

    Raises:
        InvalidGeometryError: If a dimension is not a positive length.
    """
    return Definition(
        id=id,
        operation="cylinder",
        parameters={
            "radius": _positive_length(radius, units=units, name="cylinder radius"),
            "height": _positive_length(height, units=units, name="cylinder height"),
        },
        metadata=metadata or {},
    )


def Cone(
    *,
    bottom_radius: object,
    top_radius: object,
    height: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a cone or conical frustum centred on the origin.

    Args:
        bottom_radius: Positive bottom radius.
        top_radius: Non-negative top radius; zero creates a pointed cone.
        height: Positive axial height.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable cone definition.

    Raises:
        InvalidGeometryError: If a radius or the height is invalid.
    """
    bottom = _positive_length(bottom_radius, units=units, name="cone bottom radius")
    top = as_length(top_radius, default_unit=units)
    if top.magnitude < 0:
        message = "cone top radius must be non-negative"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="cone",
        parameters={
            "bottom_radius": bottom,
            "top_radius": top,
            "height": _positive_length(height, units=units, name="cone height"),
        },
        metadata=metadata or {},
    )


def Torus(
    *,
    major_radius: object,
    minor_radius: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a ring torus centred on the origin.

    Args:
        major_radius: Distance from the origin to the tube centreline.
        minor_radius: Tube radius, smaller than ``major_radius``.
        id: Stable definition identifier.
        units: Unit applied to bare dimensions.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable torus definition.

    Raises:
        InvalidGeometryError: If the radii do not describe a ring torus.
    """
    major = _positive_length(major_radius, units=units, name="torus major radius")
    minor = _positive_length(minor_radius, units=units, name="torus minor radius")
    if minor.to(major.units).magnitude >= major.magnitude:
        message = "torus minor radius must be smaller than its major radius"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="torus",
        parameters={"major_radius": major, "minor_radius": minor},
        metadata=metadata or {},
    )
