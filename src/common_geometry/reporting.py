"""Unit-aware inventories of evaluated occurrences with JSON, CSV, and pandas exports."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from importlib import import_module
from io import StringIO
from math import isfinite
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, cast

import pint

from common_geometry.backends.protocols import EvaluatedObject
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.parameters.units import Quantity, units

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from common_geometry.backends.protocols import EvaluatedResult
    from common_geometry.materials import MaterialDefinition

_IDENTITY_COLUMNS = (
    "name",
    "tag",
    "tag_hierarchy",
    "path",
    "parent_path",
    "depth",
    "definition_id",
    "occurrence_id",
    "operation",
    "material_id",
)
_COLUMNS = (
    *_IDENTITY_COLUMNS,
    "material_name",
    "volume_mm3",
    "surface_area_mm2",
    "density_kg_m3",
    "mass_kg",
    "x_mm",
    "y_mm",
    "z_mm",
    "material_properties",
    "metadata",
    "issues",
)


def _quantity_data(value: object) -> dict[str, Any] | None:
    if value is None:
        return None
    if not isinstance(value, pint.Quantity):
        message = "material properties and measurements must be unit-bearing quantities"
        raise InvalidGeometryError(message)
    try:
        magnitude = float(cast("float", value.magnitude))
    except (TypeError, ValueError) as error:
        message = "manifest quantities must have scalar numeric magnitudes"
        raise InvalidGeometryError(message) from error
    if not isfinite(magnitude):
        message = "manifest quantities must be finite"
        raise InvalidGeometryError(message)
    return {"value": magnitude, "unit": str(value.units)}


def _total(values: Sequence[Quantity | None], unit: str) -> Quantity | None:
    total = 0.0
    for value in values:
        if value is None:
            return None
        total += float(value.to(unit).magnitude)
    return units.Quantity(total, unit)


@dataclass(frozen=True, slots=True)
class ObjectRecord(EvaluatedObject):
    """One built leaf occurrence with resolved material and calculated physical properties.

    Names come from effective ``name`` metadata, falling back to the local location tag.
    Occurrence metadata overrides definition metadata. Mass assumes uniform density over
    the measured solid volume; unknown material or density leaves mass unknown.
    """

    name: str
    material_id: str | None
    material: MaterialDefinition | None
    density: Quantity | None
    mass: Quantity | None
    issues: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-compatible fields with explicit units and material provenance.

        Returns:
            A dictionary retaining hierarchy, measurements, metadata, and all properties.
        """
        material = None
        if self.material is not None:
            material = {
                "id": self.material.id,
                "name": self.material.name,
                "properties": {
                    key: _quantity_data(value) for key, value in self.material.properties.items()
                },
                "source_uri": self.material.source_uri,
                "source_version": self.material.source_version,
            }
        return {
            "name": self.name,
            "tag": self.tag,
            "tag_hierarchy": list(self.tag_hierarchy),
            "path": self.path,
            "parent_path": self.parent_path,
            "depth": self.depth,
            "definition_id": self.definition_id,
            "occurrence_id": self.occurrence_id,
            "operation": self.operation,
            "material_id": self.material_id,
            "material": material,
            "volume": _quantity_data(self.volume),
            "surface_area": _quantity_data(self.surface_area),
            "density": _quantity_data(self.density),
            "mass": _quantity_data(self.mass),
            "position": [_quantity_data(component.to(units.mm)) for component in self.position],
            "metadata": dict(self.metadata),
            "issues": list(self.issues),
        }


@dataclass(frozen=True, slots=True)
class ObjectManifest:
    """Occurrence inventory whose totals exclude parent assemblies and Boolean operands.

    Totals are sums of occurrences, without subtracting overlaps between separate parts.
    A total is None if any row lacks that measurement; unknown mass is never treated as zero.
    """

    root_id: str
    objects: tuple[ObjectRecord, ...]
    provenance: Mapping[str, str]

    @property
    def total_volume(self) -> Quantity | None:
        """Sum of leaf volumes, or None when any volume is unknown."""
        return _total([item.volume for item in self.objects], "mm**3")

    @property
    def total_mass(self) -> Quantity | None:
        """Sum of occurrence masses, or None when any mass is unknown."""
        return _total([item.mass for item in self.objects], "kg")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compatible manifest with unit-bearing totals.

        Returns:
            A versioned report, independent of recipe persistence and native CAD handles.
        """
        return {
            "format_version": 1,
            "root_id": self.root_id,
            "provenance": dict(self.provenance),
            "object_count": len(self.objects),
            "total_volume": _quantity_data(self.total_volume),
            "total_mass": _quantity_data(self.total_mass),
            "objects": [item.to_dict() for item in self.objects],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialize the report as JSON, with unknown values represented by null.

        Args:
            indent: Number of spaces per indentation level.

        Returns:
            JSON containing explicit units for all material properties and measurements.
        """
        return json.dumps(self.to_dict(), indent=indent, allow_nan=False)

    def to_rows(self) -> list[dict[str, Any]]:
        """Return flat rows for tabular exports with units in numeric column names.

        Returns:
            Rows using mm, mm², mm³, kg/m³, and kg. Nested property and metadata mappings
            remain dictionaries; missing numbers remain None.
        """
        rows = []
        for item in self.objects:
            data = item.to_dict()
            row = {key: data[key] for key in _IDENTITY_COLUMNS}
            row.update(
                material_name=item.material.name if item.material else None,
                volume_mm3=float(item.volume.to(units.mm**3).magnitude)
                if item.volume is not None
                else None,
                surface_area_mm2=float(item.surface_area.to(units.mm**2).magnitude)
                if item.surface_area is not None
                else None,
                density_kg_m3=float(item.density.to(units.kg / units.m**3).magnitude)
                if item.density is not None
                else None,
                mass_kg=float(item.mass.to(units.kg).magnitude) if item.mass is not None else None,
                material_properties=data["material"]["properties"] if item.material else {},
                metadata=dict(item.metadata),
                issues=list(item.issues),
            )
            for axis, coordinate in zip(("x_mm", "y_mm", "z_mm"), item.position, strict=True):
                row[axis] = float(coordinate.to(units.mm).magnitude)
            rows.append(row)
        return rows

    def to_csv(self) -> str:
        """Serialize flat rows with blanks for unknown numbers and JSON for nested fields.

        Returns:
            CSV text with a header even when the model contains no objects.
        """
        output = StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=_COLUMNS)
        writer.writeheader()
        for row in self.to_rows():
            for key in ("tag_hierarchy", "material_properties", "metadata", "issues"):
                row[key] = json.dumps(row[key], allow_nan=False)
            writer.writerow(row)
        return output.getvalue()

    def to_dataframe(self) -> Any:  # ruff: ignore[any-type] - pandas is optional and dynamically loaded.
        """Create a pandas DataFrame without requiring pandas for other exports.

        Returns:
            A pandas DataFrame with the same columns and units as ``to_rows()``.

        Raises:
            ImportError: If pandas is not installed. Install it with ``uv pip install pandas``.
            ModuleNotFoundError: If an installed pandas package is missing a dependency.
        """
        try:
            pandas = import_module("pandas")
        except ModuleNotFoundError as error:
            if error.name != "pandas":
                raise
            message = "DataFrame export requires pandas; install it with 'uv pip install pandas'"
            raise ImportError(message) from error
        return pandas.DataFrame(self.to_rows(), columns=_COLUMNS)

    def write_json(self, path: str | Path) -> Path:
        """Write a JSON report as UTF-8, replacing an existing file.

        Args:
            path: Destination in an existing directory.

        Returns:
            The written file's path.
        """
        destination = Path(path)
        destination.write_text(self.to_json() + "\n", encoding="utf-8")
        return destination

    def write_csv(self, path: str | Path) -> Path:
        """Write a UTF-8 CSV report, replacing an existing file.

        Args:
            path: Destination in an existing directory.

        Returns:
            The written file's path.
        """
        destination = Path(path)
        destination.write_text(self.to_csv(), encoding="utf-8", newline="")
        return destination


def _density(value: object, material_id: str) -> Quantity:
    if not isinstance(value, pint.Quantity):
        message = f"material {material_id!r} density must be a unit-bearing quantity"
        raise InvalidGeometryError(message)
    _quantity_data(value)
    try:
        density = value.to("kg / m**3")
    except pint.DimensionalityError as error:
        message = f"material {material_id!r} density must have mass/volume dimensions"
        raise InvalidGeometryError(message) from error
    _quantity_data(density)
    if float(cast("float", density.magnitude)) < 0:
        message = f"material {material_id!r} density must be non-negative"
        raise InvalidGeometryError(message)
    return density


def _record(item: EvaluatedObject, catalogue: Mapping[str, MaterialDefinition]) -> ObjectRecord:
    name = item.metadata.get("name", item.tag)
    material_id = item.metadata.get("material_id")
    if not isinstance(name, str) or (material_id is not None and not isinstance(material_id, str)):
        message = "object name and material_id metadata must be strings"
        raise InvalidGeometryError(message)
    material = catalogue.get(material_id) if material_id is not None else None
    issues = []
    density = None
    if material is None:
        issues.append(
            "material not assigned" if material_id is None else f"unknown material: {material_id}"
        )
    elif "density" not in material.properties:
        issues.append(f"density missing for material: {material.id}")
    else:
        density = _density(material.properties["density"], material.id)
    if item.volume is None:
        issues.append("object contains no solids; volume and mass are unknown")
    mass = (
        (density * item.volume).to(units.kg)
        if density is not None and item.volume is not None
        else None
    )
    _quantity_data(mass)
    return ObjectRecord(
        path=item.path,
        tag=item.tag,
        tag_hierarchy=item.tag_hierarchy,
        parent_path=item.parent_path,
        depth=item.depth,
        definition_id=item.definition_id,
        occurrence_id=item.occurrence_id,
        operation=item.operation,
        position=item.position,
        metadata=item.metadata,
        volume=item.volume,
        surface_area=item.surface_area,
        name=name,
        material_id=material_id,
        material=material,
        density=density,
        mass=mass,
        issues=tuple(issues),
    )


def build_manifest(
    result: EvaluatedResult, *, materials: Iterable[MaterialDefinition] = ()
) -> ObjectManifest:
    """Resolve a catalogue against measured leaf occurrences of an evaluated result.

    Args:
        result: Evaluation containing built-object measurements and a root identifier.
        materials: Material definitions referenced by effective ``material_id`` metadata.

    Returns:
        A report with one row per occurrence, unit-aware measurements, and calculated masses.

    Raises:
        InvalidGeometryError: If measurements are unavailable, material IDs are duplicated,
            or names, density units, or density magnitudes are invalid.
    """
    if result.root_id is None:
        message = "the backend did not supply built-object measurements for this result"
        raise InvalidGeometryError(message)
    catalogue = {}
    for material in materials:
        if material.id in catalogue:
            message = f"duplicate material identifier: {material.id!r}"
            raise InvalidGeometryError(message)
        catalogue[material.id] = material
    return ObjectManifest(
        root_id=result.root_id,
        objects=tuple(_record(item, catalogue) for item in result.objects),
        provenance=MappingProxyType(dict(result.provenance)),
    )


__all__ = ["ObjectManifest", "ObjectRecord", "build_manifest"]
