"""Typed recipes for transformations and constructive solid geometry."""

from __future__ import annotations

from math import isclose
from numbers import Real
from typing import TYPE_CHECKING, cast

from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import Definition
from common_geometry.parameters.units import Unit, as_angle, as_factor, as_point

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from common_geometry.metadata import JsonValue

_VECTOR_DIMENSION = 3
_MINIMUM_BOOLEAN_INPUTS = 2


def _direction(value: Sequence[object], *, name: str) -> tuple[float, float, float]:
    if len(value) != _VECTOR_DIMENSION or any(
        not isinstance(component, Real) for component in value
    ):
        message = f"{name} must contain three real, dimensionless components"
        raise InvalidGeometryError(message)
    resolved = tuple(float(cast("float", component)) for component in value)
    if isclose(sum(component * component for component in resolved), 0.0):
        message = f"{name} must be non-zero"
        raise InvalidGeometryError(message)
    return cast("tuple[float, float, float]", resolved)


def Translate(
    model: Definition,
    offset: tuple[object, ...],
    *,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Translate geometry without changing its source recipe.

    Args:
        model: Geometry to move.
        offset: Two- or three-dimensional translation vector.
        id: Stable operation identifier.
        units: Unit applied to bare coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable translation operation.

    Raises:
        InvalidGeometryError: If the offset is not a two- or three-dimensional length vector.

    Examples:
        >>> from common_geometry import Box, Translate, units as u
        >>> source = Box(length=1, width=2, height=3, units=u.mm, id="box")
        >>> moved = Translate(source, (10, 0, 0), units=u.mm, id="moved")
        >>> moved.inputs == (source,)
        True
    """
    resolved = as_point(offset, default_unit=units)
    if len(resolved) not in {2, 3}:
        message = "translation offsets must contain two or three coordinates"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="translate",
        parameters={"offset": resolved},
        inputs=(model,),
        metadata=metadata or {},
    )


def Rotate(
    model: Definition,
    *,
    angle: object,
    id: str,
    axis: Sequence[object] = (0, 0, 1),
    origin: tuple[object, ...] = (0, 0, 0),
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Rotate geometry around an arbitrary axis.

    Bare angles are interpreted as degrees. Axis components are dimensionless while the
    axis origin is length-valued.

    Args:
        model: Geometry to rotate.
        angle: Angular quantity or a bare number in degrees.
        id: Stable operation identifier.
        axis: Non-zero, dimensionless axis direction.
        origin: A point on the rotation axis.
        units: Unit applied to bare origin coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable rotation operation.
    """
    return Definition(
        id=id,
        operation="rotate",
        parameters={
            "angle": as_angle(angle),
            "axis": _direction(axis, name="rotation axis"),
            "origin": as_point(origin, default_unit=units),
        },
        inputs=(model,),
        metadata=metadata or {},
    )


def Mirror(
    model: Definition,
    *,
    id: str,
    normal: Sequence[object] = (1, 0, 0),
    origin: tuple[object, ...] = (0, 0, 0),
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Mirror geometry across a plane.

    Args:
        model: Geometry to mirror.
        id: Stable operation identifier.
        normal: Non-zero, dimensionless plane normal.
        origin: Point on the mirror plane.
        units: Unit applied to bare origin coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable mirror operation.
    """
    return Definition(
        id=id,
        operation="mirror",
        parameters={
            "normal": _direction(normal, name="mirror-plane normal"),
            "origin": as_point(origin, default_unit=units),
        },
        inputs=(model,),
        metadata=metadata or {},
    )


def Scale(
    model: Definition,
    *,
    factor: object,
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Uniformly scale geometry about the origin.

    Args:
        model: Geometry to scale.
        factor: Positive dimensionless scale factor.
        id: Stable operation identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable scale operation.

    Raises:
        InvalidGeometryError: If ``factor`` is dimensional or non-positive.
    """
    return Definition(
        id=id,
        operation="scale",
        parameters={"factor": as_factor(factor)},
        inputs=(model,),
        metadata=metadata or {},
    )


def Union(
    *models: Definition,
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Fuse two or more shapes.

    Args:
        *models: Shapes to fuse.
        id: Stable operation identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable Boolean-union operation.

    Raises:
        InvalidGeometryError: If fewer than two shapes are supplied.
    """
    if len(models) < _MINIMUM_BOOLEAN_INPUTS:
        message = "union requires at least two inputs"
        raise InvalidGeometryError(message)
    return Definition(id=id, operation="union", inputs=models, metadata=metadata or {})


def Difference(
    base: Definition,
    *tools: Definition,
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Subtract one or more tool shapes from a base shape.

    Args:
        base: Shape from which material is removed.
        *tools: Shapes to subtract in order.
        id: Stable operation identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable Boolean-difference operation.

    Raises:
        InvalidGeometryError: If no subtraction tool is supplied.
    """
    if not tools:
        message = "difference requires at least one tool"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="difference",
        inputs=(base, *tools),
        metadata=metadata or {},
    )


def Intersection(
    *models: Definition,
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Keep the volume or area common to two or more shapes.

    Args:
        *models: Shapes to intersect.
        id: Stable operation identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable Boolean-intersection operation.

    Raises:
        InvalidGeometryError: If fewer than two shapes are supplied.
    """
    if len(models) < _MINIMUM_BOOLEAN_INPUTS:
        message = "intersection requires at least two inputs"
        raise InvalidGeometryError(message)
    return Definition(id=id, operation="intersection", inputs=models, metadata=metadata or {})


def Revolve(
    profile: Definition,
    *,
    angle: object = 360,
    id: str,
    axis: Sequence[object] = (0, 0, 1),
    origin: tuple[object, ...] = (0, 0, 0),
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Revolve a planar profile around an arbitrary axis.

    Args:
        profile: Filled planar profile to revolve.
        angle: Revolution angle; bare values are degrees.
        id: Stable operation identifier.
        axis: Non-zero, dimensionless axis direction.
        origin: Point on the revolution axis.
        units: Unit applied to bare origin coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable revolve operation.
    """
    return Definition(
        id=id,
        operation="revolve",
        parameters={
            "angle": as_angle(angle),
            "axis": _direction(axis, name="revolution axis"),
            "origin": as_point(origin, default_unit=units),
        },
        inputs=(profile,),
        metadata=metadata or {},
    )


def Section(
    model: Definition,
    *,
    id: str,
    normal: Sequence[object] = (0, 0, 1),
    origin: tuple[object, ...] = (0, 0, 0),
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Intersect a shape with a plane and return a planar section.

    Args:
        model: Geometry to section.
        id: Stable operation identifier.
        normal: Non-zero, dimensionless section-plane normal.
        origin: Point on the section plane.
        units: Unit applied to bare origin coordinates.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable section operation.
    """
    return Definition(
        id=id,
        operation="section",
        parameters={
            "normal": _direction(normal, name="section-plane normal"),
            "origin": as_point(origin, default_unit=units),
        },
        inputs=(model,),
        metadata=metadata or {},
    )
