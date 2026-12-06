"""Backend-independent manifest validation and optional-dependency contracts."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING, cast

import pytest

from common_geometry import units as u
from common_geometry.backends.protocols import EvaluatedObject, EvaluatedResult
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import MaterialDefinition
from common_geometry.reporting import ObjectManifest, build_manifest

if TYPE_CHECKING:
    from pathlib import Path

    from common_geometry.parameters.units import Quantity


@pytest.fixture
def measured_object() -> EvaluatedObject:
    """Supply independent backend measurements without loading a native kernel.

    Returns:
        A one-cubic-centimetre part with known placement and surface area.
    """
    return EvaluatedObject(
        path="root/part",
        tag="part",
        tag_hierarchy=("root", "part"),
        parent_path="root",
        depth=1,
        definition_id="cube",
        occurrence_id="part",
        operation="box",
        position=(1 * u.cm, 2 * u.mm, 0 * u.mm),
        metadata={"material_id": "steel"},
        volume=1 * u.cm**3,
        surface_area=6 * u.cm**2,
    )


def _manifest(item: EvaluatedObject, material: MaterialDefinition | None = None) -> ObjectManifest:
    return build_manifest(
        EvaluatedResult(native=None, root_id="root", objects=(item,)),
        materials=() if material is None else (material,),
    )


@pytest.mark.parametrize("metadata", [{"name": 12}, {"material_id": False}, {"name": None}])
def test_invalid_semantic_field_types(
    measured_object: EvaluatedObject, metadata: dict[str, object]
) -> None:
    """Reject non-string names and material references from any backend."""
    with pytest.raises(InvalidGeometryError, match="must be strings"):
        _manifest(replace(measured_object, metadata=metadata))


@pytest.mark.parametrize(
    "value", [1, float("nan") * u.mm**3, float("inf") * u.mm**3, u.Quantity([1, 2], u.mm**3)]
)
def test_invalid_measurements(measured_object: EvaluatedObject, value: object) -> None:
    """Require finite scalar quantities when measurements are exported."""
    manifest = _manifest(replace(measured_object, surface_area=cast("Quantity", value)))
    with pytest.raises(InvalidGeometryError, match="quantit"):
        manifest.to_json()


def test_legacy_density_must_be_quantity(measured_object: EvaluatedObject) -> None:
    """Validate legacy properties at the reporting boundary."""
    material = MaterialDefinition(id="steel", properties={"density": cast("Quantity", 7850)})
    with pytest.raises(InvalidGeometryError, match="unit-bearing"):
        _manifest(measured_object, material)


def test_mass_conversion_and_flat_rows(measured_object: EvaluatedObject) -> None:
    """Convert independently supplied measurements to the documented export units."""
    material = MaterialDefinition(id="steel", density=7.85 * u.g / u.cm**3)
    manifest = _manifest(measured_object, material)
    (row,) = manifest.to_rows()
    assert row["volume_mm3"] == pytest.approx(1000)
    assert row["surface_area_mm2"] == pytest.approx(600)
    assert row["density_kg_m3"] == pytest.approx(7850)
    assert row["mass_kg"] == pytest.approx(0.00785)
    assert [row[key] for key in ("x_mm", "y_mm", "z_mm")] == pytest.approx([10, 2, 0])
    assert manifest.objects[0].issues == ()


def test_unknown_measurement_propagates_to_totals(measured_object: EvaluatedObject) -> None:
    """Preserve unknown totals when only some occurrences have solid measurements."""
    profile = replace(measured_object, path="root/profile", volume=None, surface_area=None)
    result = EvaluatedResult(native=None, root_id="root", objects=(measured_object, profile))
    manifest = build_manifest(
        result, materials=[MaterialDefinition(id="steel", density=1 * u.g / u.cm**3)]
    )
    assert manifest.total_volume is None
    assert manifest.total_mass is None
    assert manifest.objects[0].mass is not None
    assert manifest.objects[1].mass is None


@pytest.mark.parametrize("missing", ["pandas", "numpy"])
def test_dataframe_missing_dependencies(missing: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Explain an absent pandas installation and preserve its dependency failures."""

    def fail_import(_name: str) -> None:
        raise ModuleNotFoundError(name=missing)

    monkeypatch.setattr("common_geometry.reporting.import_module", fail_import)
    manifest = build_manifest(EvaluatedResult(native=None, root_id="empty"))
    if missing == "pandas":
        with pytest.raises(ImportError, match="requires pandas"):
            manifest.to_dataframe()
    else:
        with pytest.raises(ModuleNotFoundError) as error:
            manifest.to_dataframe()
        assert error.value.name == missing


def test_report_files_replace_existing_content(
    measured_object: EvaluatedObject, tmp_path: Path
) -> None:
    """Overwrite stale files with valid UTF-8 reports and preserve Unicode metadata."""
    item = replace(measured_object, metadata={"name": "Pièce 東京"})
    manifest = _manifest(item)
    json_path = tmp_path / "objects.json"
    csv_path = tmp_path / "objects.csv"
    json_path.write_text("stale", encoding="utf-8")
    csv_path.write_text("stale", encoding="utf-8")
    assert manifest.write_json(str(json_path)) == json_path
    assert manifest.write_csv(str(csv_path)) == csv_path
    assert json.loads(json_path.read_text(encoding="utf-8"))["objects"][0]["name"] == "Pièce 東京"
    assert "Pièce 東京" in csv_path.read_text(encoding="utf-8")


def test_provenance_is_copied_and_read_only() -> None:
    """Detach report provenance from a mutable backend result."""
    result = EvaluatedResult(native=None, root_id="empty", provenance={"backend": "test"})
    manifest = build_manifest(result)
    result.provenance["backend"] = "changed"
    assert manifest.provenance["backend"] == "test"
    with pytest.raises(TypeError):
        cast("dict[str, str]", manifest.provenance)["backend"] = "changed"
