"""Initial typed facade over the generic recipe records."""

from __future__ import annotations

from typing import TYPE_CHECKING

from common_geometry.exceptions import InvalidGeometryError
from common_geometry.model import AssemblyDefinition, Definition, Instance
from common_geometry.parameters.units import Unit, as_length, as_point

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from common_geometry.metadata import JsonValue


def Line(
    start: tuple[object, ...],
    end: tuple[object, ...],
    *,
    units: Unit | None = None,
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a bounded straight edge recipe.

    Coordinates may be explicit quantities or bare numbers interpreted through ``units``.
    Explicit quantities retain their authored units. The endpoints must use the same
    embedding dimension and must describe a non-zero-length edge.

    Args:
        start: Start point with one, two, or three coordinates.
        end: End point with the same embedding dimension as ``start``.
        units: Unit applied to bare coordinate values. Bare zero is always accepted.
        id: Stable definition identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable line definition without any backend-native geometry.

    Raises:
        InvalidGeometryError: If coordinates are invalid, dimensionally incompatible, or
            describe coincident endpoints.

    Examples:
        Create a metric line using a unit context:

        >>> from common_geometry import Line, units as u
        >>> edge = Line((0, 0), (25, 10), units=u.mm, id="edge")
        >>> edge.parameters["end"][0]
        <Quantity(25, 'millimeter')>

        Explicit quantities can mix compatible units:

        >>> mixed = Line((0, 0), (2 * u.inch, 30 * u.mm), id="mixed")
        >>> mixed.parameters["end"][0].to(u.mm).magnitude
        50.8
    """
    start_point = as_point(start, default_unit=units)
    end_point = as_point(end, default_unit=units)
    if len(start_point) != len(end_point):
        message = "line endpoints must have the same embedding dimension"
        raise InvalidGeometryError(message)
    if all(
        a.to_base_units().magnitude == b.to_base_units().magnitude
        for a, b in zip(start_point, end_point, strict=True)
    ):
        message = "line endpoints must be distinct"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="line",
        parameters={"start": start_point, "end": end_point},
        metadata=metadata or {},
    )


def Sphere(
    *,
    radius: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a solid sphere recipe.

    Args:
        radius: Positive radius as a quantity or a bare value interpreted through ``units``.
        id: Stable definition identifier.
        units: Unit applied to a bare radius.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable sphere definition.

    Raises:
        InvalidGeometryError: If the radius is non-positive or is not a length.

    Examples:
        >>> from common_geometry import Sphere, units as u
        >>> ball = Sphere(radius=1 * u.cm, id="ball")
        >>> ball.parameters["radius"].to(u.mm).magnitude
        10.0
    """
    resolved_radius = as_length(radius, default_unit=units)
    if resolved_radius.magnitude <= 0:
        message = "sphere radius must be positive"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="sphere",
        parameters={"radius": resolved_radius},
        metadata=metadata or {},
    )


def Sheet(
    *,
    boundary: Sequence[Definition],
    holes: Sequence[Definition] = (),
    id: str,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create a planar-region recipe from explicit outer and inner boundaries.

    Connectivity, closure, coplanarity, and intersection checks belong to the Stage 3
    validation service; this constructor establishes explicit source references.

    Args:
        boundary: Ordered curve definitions forming the outer boundary.
        holes: Curve definitions forming inner boundaries.
        id: Stable definition identifier.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable sheet operation retaining all boundary source definitions.

    Raises:
        InvalidGeometryError: If the outer boundary is empty or an input is not a supported
            curve definition.

    Examples:
        >>> from common_geometry import Line, Sheet, units as u
        >>> edges = [
        ...     Line((0, 0), (1, 0), units=u.cm, id="bottom"),
        ...     Line((1, 0), (1, 1), units=u.cm, id="right"),
        ...     Line((1, 1), (0, 1), units=u.cm, id="top"),
        ...     Line((0, 1), (0, 0), units=u.cm, id="left"),
        ... ]
        >>> profile = Sheet(boundary=edges, id="profile")
        >>> profile.parameters["boundary_ids"]
        ('bottom', 'right', 'top', 'left')
    """
    if not boundary:
        message = "a sheet requires an outer boundary"
        raise InvalidGeometryError(message)
    curves = (*boundary, *holes)
    if any(item.operation not in {"line", "circle", "three_point_arc"} for item in curves):
        message = "sheet boundaries must be curve definitions"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="sheet",
        parameters={
            "boundary_ids": tuple(item.id for item in boundary),
            "hole_ids": tuple(item.id for item in holes),
        },
        inputs=tuple(boundary) + tuple(holes),
        metadata=metadata or {},
    )


def Extrude(
    profile: Definition,
    *,
    distance: object,
    id: str,
    units: Unit | None = None,
    metadata: Mapping[str, JsonValue] | None = None,
) -> Definition:
    """Create an explicit linear extrusion operation.

    Args:
        profile: Source planar-region definition.
        distance: Signed, non-zero extrusion distance.
        id: Stable operation identifier.
        units: Unit applied to a bare distance.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable extrusion operation referencing ``profile``.

    Raises:
        InvalidGeometryError: If the distance is zero or is not a length.

    Examples:
        >>> from common_geometry import Extrude, Line, Sheet, units as u
        >>> edges = [
        ...     Line((0, 0), (1, 0), units=u.mm, id="b"),
        ...     Line((1, 0), (1, 1), units=u.mm, id="r"),
        ...     Line((1, 1), (0, 1), units=u.mm, id="t"),
        ...     Line((0, 1), (0, 0), units=u.mm, id="l"),
        ... ]
        >>> solid = Extrude(Sheet(boundary=edges, id="p"), distance=2 * u.mm, id="s")
        >>> solid.inputs[0].id
        'p'
    """
    resolved_distance = as_length(distance, default_unit=units)
    if resolved_distance.magnitude == 0:
        message = "extrusion distance must be non-zero"
        raise InvalidGeometryError(message)
    return Definition(
        id=id,
        operation="extrude",
        parameters={"distance": resolved_distance},
        inputs=(profile,),
        metadata=metadata or {},
    )


def Assembly(
    *,
    id: str,
    children: Sequence[Definition | Instance | AssemblyDefinition],
    metadata: Mapping[str, JsonValue] | None = None,
) -> AssemblyDefinition:
    """Create a non-fusing assembly definition.

    Assembly membership preserves hierarchy and ordering. Direct definitions and nested
    assembly definitions are normalized into zero-translation instances when their tags are
    unique. Repeated definitions require explicit instances with unique sibling-local tags.
    Membership does not imply Boolean fusion, partitioning, physical contact, shared topology,
    or conformal meshing.

    Args:
        id: Stable assembly definition identifier.
        children: Ordered definitions, occurrences, or nested assemblies. Direct children
            are normalized into identity-placement instances.
        metadata: Portable JSON-compatible semantic metadata.

    Returns:
        An immutable assembly definition containing only instances.

    Raises:
        InvalidGeometryError: If direct children repeat or sibling tags or IDs collide.

    Examples:
        >>> from common_geometry import Assembly, Sphere, units as u
        >>> ball = Sphere(radius=1 * u.cm, id="ball")
        >>> occurrence = ball.instance(id="ball-2", position=(3 * u.cm, 0, 0))
        >>> model = Assembly(id="model", children=[ball, occurrence])
        >>> [(child.tag, child.definition.id) for child in model.children]
        [('ball', 'ball'), ('ball-2', 'ball')]
    """
    return AssemblyDefinition.from_children(id=id, children=children, metadata=metadata)
