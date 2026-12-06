"""build123d/OpenCASCADE evaluation for portable geometry recipes."""

from __future__ import annotations

from types import MappingProxyType
from typing import TYPE_CHECKING, Any, TypeAlias, cast

import build123d as bd

from common_geometry.backends.protocols import BackendCapabilities, EvaluatedObject, EvaluatedResult
from common_geometry.exceptions import (
    BackendEvaluationError,
    InvalidGeometryError,
    UnsupportedCapabilityError,
)
from common_geometry.model import AssemblyDefinition, Definition, Instance, OccurrencePath
from common_geometry.parameters.units import Quantity, units

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from common_geometry.model import OccurrenceContext

NativeShape: TypeAlias = bd.Shape[Any]


_OPERATIONS = frozenset(
    {
        "box",
        "circle",
        "cone",
        "cylinder",
        "difference",
        "ellipse",
        "extrude",
        "intersection",
        "line",
        "mirror",
        "polygon",
        "rectangle",
        "revolve",
        "rotate",
        "scale",
        "section",
        "sheet",
        "sphere",
        "torus",
        "translate",
        "union",
    }
)


def _millimetres(value: object) -> float:
    return float(cast("Quantity", value).to(units.mm).magnitude)


def _degrees(value: object) -> float:
    return float(cast("Quantity", value).to(units.degree).magnitude)


def _point(value: object) -> tuple[float, float, float]:
    coordinates = tuple(_millimetres(item) for item in cast("Sequence[object]", value))
    return cast("tuple[float, float, float]", (*coordinates, 0.0, 0.0)[:3])


def _vector(value: object) -> tuple[float, float, float]:
    return cast("tuple[float, float, float]", tuple(cast("Sequence[float]", value)))


def _add_offsets(
    left: tuple[float, float, float], right: tuple[float, float, float]
) -> tuple[float, float, float]:
    return cast(
        "tuple[float, float, float]",
        tuple(a + b for a, b in zip(left, right, strict=True)),
    )


class Build123dBackend:
    """Evaluate backend-neutral recipes with build123d in millimetres.

    build123d and OpenCASCADE use unitless floating-point coordinates. This adapter fixes
    the native coordinate convention to millimetres and converts every Pint length at the
    evaluation boundary. Recipe quantities remain unchanged.

    Examples:
        >>> from common_geometry import Box, units as u
        >>> backend = Build123dBackend()
        >>> result = backend.evaluate(Box(length=1, width=2, height=3, units=u.cm, id="box"))
        >>> round(result.native.volume)
        6000
    """

    name = "build123d"
    capabilities = BackendCapabilities(
        operations=_OPERATIONS,
        embedding_dimensions=frozenset({2, 3}),
        supports_topology_history=False,
    )

    def evaluate(self, model: Definition | AssemblyDefinition) -> EvaluatedResult:
        """Evaluate a recipe tree and return its native shape plus source correspondence.

        Args:
            model: Root definition or assembly.

        Returns:
            Native build123d geometry and an identifier-to-shape correspondence map.

        Raises:
            InvalidGeometryError: If evaluated boundaries cannot form the requested geometry.
            UnsupportedCapabilityError: If an operation has no declared implementation.
            BackendEvaluationError: If build123d or OpenCASCADE rejects valid recipe data.
        """
        topology: dict[str, tuple[NativeShape, ...]] = {}
        try:
            native = self._evaluate_model(model, topology)
            objects = self._measure_objects(model, topology)
        except (InvalidGeometryError, UnsupportedCapabilityError):
            raise
        except Exception as error:
            message = f"build123d failed while evaluating {model.id!r}: {error}"
            raise BackendEvaluationError(message) from error
        return EvaluatedResult(
            native=native,
            topology=cast("dict[str, tuple[object, ...]]", topology),
            provenance={"backend": self.name, "native_length_unit": "millimetre"},
            root_id=model.id,
            objects=objects,
        )

    @staticmethod
    def _measure_objects(
        model: Definition | AssemblyDefinition,
        topology: Mapping[str, tuple[NativeShape, ...]],
    ) -> tuple[EvaluatedObject, ...]:
        if isinstance(model, Definition):
            return (_measure_object(model, model.id, topology),)
        return tuple(
            _measure_object(
                occurrence.instance.definition,
                occurrence.path.location_tag,
                topology,
                occurrence=occurrence,
            )
            for occurrence in model.occurrences()
            if isinstance(occurrence.instance.definition, Definition)
        )

    def _evaluate_model(
        self,
        model: Definition | AssemblyDefinition | Instance,
        topology: dict[str, tuple[NativeShape, ...]],
        parent_path: OccurrencePath | None = None,
        world_offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> NativeShape:
        if isinstance(model, Definition):
            native = self._evaluate_definition(model, topology)
        elif isinstance(model, Instance):
            path = (
                parent_path.child(model.tag)
                if parent_path is not None
                else OccurrencePath(segments=(model.tag,))
            )
            instance_offset = _add_offsets(world_offset, _point(model.transform.translation))
            if isinstance(model.definition, Definition):
                source = self._evaluate_model(model.definition, topology)
                native = bd.Pos(*instance_offset) * source
            else:
                native = self._evaluate_model(
                    model.definition,
                    topology,
                    path,
                    instance_offset,
                )
            topology[path.location_tag] = (native,)
        else:
            path = parent_path or OccurrencePath(segments=(model.id,))
            native = bd.Compound(
                children=[
                    self._evaluate_model(child, topology, path, world_offset)
                    for child in model.children
                ]
            )
        if not isinstance(model, Instance):
            topology[model.id] = (native,)
        return native

    def _evaluate_definition(
        self,
        definition: Definition,
        topology: dict[str, tuple[NativeShape, ...]],
    ) -> NativeShape:
        operation = definition.operation
        if operation not in self.capabilities.operations:
            message = f"{self.name} does not support operation {operation!r}"
            raise UnsupportedCapabilityError(message)

        parameters = definition.parameters
        inputs = [self._evaluate_model(item, topology) for item in definition.inputs]

        if operation == "line":
            return bd.Line(_point(parameters["start"]), _point(parameters["end"]))
        if operation == "circle":
            return bd.Circle(_millimetres(parameters["radius"]))
        if operation == "ellipse":
            return bd.Ellipse(
                _millimetres(parameters["x_radius"]),
                _millimetres(parameters["y_radius"]),
            )
        if operation == "rectangle":
            return bd.Rectangle(
                _millimetres(parameters["width"]),
                _millimetres(parameters["height"]),
            )
        if operation == "polygon":
            points = tuple(_point(item) for item in parameters["points"])
            return bd.Polygon(*points)
        if operation == "sheet":
            return self._sheet(parameters, inputs)
        if operation == "box":
            return bd.Box(
                _millimetres(parameters["length"]),
                _millimetres(parameters["width"]),
                _millimetres(parameters["height"]),
            )
        if operation == "cylinder":
            return bd.Cylinder(
                _millimetres(parameters["radius"]),
                _millimetres(parameters["height"]),
            )
        if operation == "cone":
            return bd.Cone(
                _millimetres(parameters["bottom_radius"]),
                _millimetres(parameters["top_radius"]),
                _millimetres(parameters["height"]),
            )
        if operation == "sphere":
            return bd.Sphere(_millimetres(parameters["radius"]))
        if operation == "torus":
            return bd.Torus(
                _millimetres(parameters["major_radius"]),
                _millimetres(parameters["minor_radius"]),
            )
        if operation == "translate":
            return bd.Pos(*_point(parameters["offset"])) * inputs[0]
        if operation == "rotate":
            axis = bd.Axis(_point(parameters["origin"]), _vector(parameters["axis"]))
            return inputs[0].rotate(axis, _degrees(parameters["angle"]))
        if operation == "mirror":
            plane = bd.Plane(
                origin=_point(parameters["origin"]),
                z_dir=_vector(parameters["normal"]),
            )
            mirrorable = cast(
                "bd.Edge | bd.Wire | bd.Face | bd.Compound | bd.Curve | bd.Sketch | bd.Part",
                inputs[0],
            )
            return bd.mirror(mirrorable, about=plane, mode=bd.Mode.PRIVATE)
        if operation == "scale":
            return bd.scale(
                inputs[0],
                by=cast("float", parameters["factor"]),
                about=(0, 0, 0),
                mode=bd.Mode.PRIVATE,
            )
        if operation == "union":
            return self._union(inputs)
        if operation == "difference":
            return self._difference(inputs)
        if operation == "intersection":
            return self._intersection(inputs)
        if operation == "extrude":
            profile = cast("bd.Face | bd.Sketch", inputs[0])
            return bd.extrude(profile, amount=_millimetres(parameters["distance"]))
        if operation == "revolve":
            axis = bd.Axis(_point(parameters["origin"]), _vector(parameters["axis"]))
            profile = cast("bd.Face | bd.Sketch", inputs[0])
            face = profile.face() if isinstance(profile, bd.Sketch) else profile
            return bd.revolve(
                face,
                axis=axis,
                revolution_arc=_degrees(parameters["angle"]),
            )
        if operation == "section":
            plane = bd.Plane(
                origin=_point(parameters["origin"]),
                z_dir=_vector(parameters["normal"]),
            )
            return bd.section(cast("bd.Part", inputs[0]), section_by=plane)
        message = f"operation {operation!r} was declared but has no evaluator"
        raise UnsupportedCapabilityError(message)

    @staticmethod
    def _sheet(parameters: Mapping[str, object], inputs: Sequence[NativeShape]) -> bd.Face:
        boundary_count = len(cast("Sequence[str]", parameters["boundary_ids"]))
        outer_inputs = inputs[:boundary_count]
        if len(outer_inputs) == 1 and isinstance(outer_inputs[0], (bd.Face, bd.Sketch)):
            outer = (
                outer_inputs[0].face()
                if isinstance(outer_inputs[0], bd.Sketch)
                else outer_inputs[0]
            )
            outer_wire = outer.outer_wire()
        else:
            boundary = bd.Wire.combine(cast("Sequence[bd.Edge]", outer_inputs))
            if len(boundary) != 1:
                message = "sheet outer edges must form exactly one closed wire"
                raise InvalidGeometryError(message)
            outer_wire = boundary[0]
        holes: list[bd.Wire] = []
        for item in inputs[boundary_count:]:
            if isinstance(item, bd.Sketch):
                holes.append(item.face().outer_wire())
            elif isinstance(item, bd.Face):
                holes.append(item.outer_wire())
            elif isinstance(item, bd.Wire):
                holes.append(item)
            elif isinstance(item, bd.Edge):
                holes.extend(bd.Wire.combine([item]))
            else:
                message = "sheet holes must evaluate to edges or wires"
                raise InvalidGeometryError(message)
        return bd.Face(outer_wire, holes)

    @staticmethod
    def _union(inputs: Sequence[NativeShape]) -> NativeShape:
        result = inputs[0]
        for item in inputs[1:]:
            result += item
        return result

    @staticmethod
    def _difference(inputs: Sequence[NativeShape]) -> NativeShape:
        result = inputs[0]
        for item in inputs[1:]:
            result -= item
        return result

    @staticmethod
    def _intersection(inputs: Sequence[NativeShape]) -> NativeShape:
        result = inputs[0]
        for item in inputs[1:]:
            combined = result & item
            if combined is None:
                message = "intersection produced no shape"
                raise InvalidGeometryError(message)
            result = combined
        return result


def _measure_object(
    definition: Definition,
    path: str,
    topology: Mapping[str, tuple[NativeShape, ...]],
    *,
    occurrence: OccurrenceContext | None = None,
) -> EvaluatedObject:
    solids = [solid for shape in topology[path] for solid in shape.solids()]
    return EvaluatedObject(
        path=path,
        tag=occurrence.instance.tag if occurrence else definition.id,
        tag_hierarchy=occurrence.path.segments if occurrence else (definition.id,),
        parent_path=occurrence.parent_path.location_tag if occurrence else None,
        depth=len(occurrence.path.segments) - 1 if occurrence else 0,
        definition_id=definition.id,
        occurrence_id=occurrence.instance.id if occurrence else None,
        operation=definition.operation,
        position=occurrence.world_transform.translation if occurrence else (0 * units.mm,) * 3,
        metadata=MappingProxyType(
            dict(occurrence.effective_metadata if occurrence else definition.metadata)
        ),
        volume=sum(solid.volume for solid in solids) * units.mm**3 if solids else None,
        surface_area=sum(solid.area for solid in solids) * units.mm**2 if solids else None,
    )


def evaluate(model: Definition | AssemblyDefinition) -> EvaluatedResult:
    """Evaluate a recipe using a default :class:`Build123dBackend` instance.

    Args:
        model: Root geometry or assembly definition.

    Returns:
        Native build123d geometry, correspondence, and provenance.
    """
    return Build123dBackend().evaluate(model)


__all__ = ["Build123dBackend", "evaluate"]
