"""Physical inventory reports measured by the real CAD kernel."""

from __future__ import annotations

import csv
import json
from importlib.util import find_spec
from io import StringIO
from typing import TYPE_CHECKING

import pytest

from common_geometry import Assembly, Box, Circle, Difference, Scale
from common_geometry import units as u
from common_geometry.backends import Build123dBackend, EvaluatedResult
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import (
    Composition,
    CompositionComponent,
    MaterialDefinition,
    MaterialState,
    ModellingReference,
)
from common_geometry.reporting import build_manifest

if TYPE_CHECKING:
    from pathlib import Path

    from common_geometry.parameters.units import Quantity

pytestmark = pytest.mark.cad

_VOLUME_CM3 = 1.0
_STEEL_MASS_G = 7.85
_COPPER_MASS_G = 8.96
_SCALED_SHELL_VOLUME_MM3 = 3904.0


def test_nested_occurrences_resolve_material_overrides_and_world_positions() -> None:
    """Count each placed part once and use occurrence-specific names and materials."""
    steel = MaterialDefinition(id="steel", properties={"density": 7.85 * u.g / u.cm**3})
    copper = MaterialDefinition(
        id="copper", name="Copper", properties={"density": 8960 * u.kg / u.m**3}
    )
    cube = Box(
        length=1,
        width=1,
        height=1,
        units=u.cm,
        id="cube",
        metadata={"name": "Standard cube", "material_id": steel.id},
    )
    module = Assembly(
        id="module", children=[cube.instance(id="part", tag="body", position=(5 * u.mm, 0, 0))]
    )
    copper_module = Assembly(
        id="copper-module",
        children=[
            cube.instance(
                id="part",
                tag="body",
                position=(5 * u.mm, 0, 0),
                metadata={"name": "Copper cube", "material_id": copper.id},
            )
        ],
    )
    model = Assembly(
        id="plant",
        children=[
            module.instance(id="left", tag="left", position=(10 * u.mm, 0, 0)),
            copper_module.instance(id="right", tag="right", position=(30 * u.mm, 0, 0)),
        ],
    )
    manifest = build_manifest(Build123dBackend().evaluate(model), materials=[steel, copper])
    first, second = manifest.objects

    assert [item.path for item in manifest.objects] == ["plant/left/body", "plant/right/body"]
    assert first.tag == second.tag == "body"
    assert first.tag_hierarchy == ("plant", "left", "body")
    assert second.tag_hierarchy == ("plant", "right", "body")
    first_data, second_data = json.loads(manifest.to_json())["objects"]
    assert first_data["tag"] == "body"
    assert first_data["tag_hierarchy"] == ["plant", "left", "body"]
    assert second_data["tag_hierarchy"] == ["plant", "right", "body"]
    rows = manifest.to_rows()
    assert rows[0]["tag_hierarchy"] == ["plant", "left", "body"]
    csv_rows = list(csv.DictReader(StringIO(manifest.to_csv())))
    assert csv_rows[0]["tag"] == "body"
    assert json.loads(csv_rows[0]["tag_hierarchy"]) == ["plant", "left", "body"]
    assert json.loads(csv_rows[1]["tag_hierarchy"]) == ["plant", "right", "body"]
    assert first.parent_path == "plant/left"
    assert second.depth == len(("right", "body"))
    assert first.definition_id == second.definition_id == "cube"
    assert first.name == "Standard cube"
    assert second.name == "Copper cube"
    assert first.position[0].to(u.mm).magnitude == pytest.approx(15)
    assert second.position[0].to(u.mm).magnitude == pytest.approx(35)
    assert first.volume is not None
    assert first.volume.to(u.cm**3).magnitude == pytest.approx(_VOLUME_CM3)
    assert first.mass is not None
    assert second.mass is not None
    assert first.mass.to(u.g).magnitude == pytest.approx(_STEEL_MASS_G)
    assert second.mass.to(u.g).magnitude == pytest.approx(_COPPER_MASS_G)
    assert manifest.total_mass is not None
    assert manifest.total_mass.to(u.g).magnitude == pytest.approx(_STEEL_MASS_G + _COPPER_MASS_G)
    assert manifest.total_volume is not None
    assert manifest.total_volume.to(u.cm**3).magnitude == pytest.approx(2 * _VOLUME_CM3)


def test_manifest_measures_final_scaled_boolean_and_excludes_operands() -> None:
    """Use actual post-operation volume without including the cutters or original body."""
    outer = Box(length=10, width=10, height=10, units=u.mm, id="outer")
    inner = Box(length=8, width=8, height=8, units=u.mm, id="inner")
    shell = Scale(
        Difference(outer, inner, id="shell"),
        factor=2,
        id="scaled",
        metadata={"material_id": "steel"},
    )
    steel = MaterialDefinition(id="steel", properties={"density": 7850 * u.kg / u.m**3})
    manifest = build_manifest(Build123dBackend().evaluate(shell), materials=[steel])
    (item,) = manifest.objects

    assert item.path == "scaled"
    assert item.tag == "scaled"
    assert item.tag_hierarchy == ("scaled",)
    assert item.parent_path is None
    assert item.depth == 0
    assert item.occurrence_id is None
    assert item.volume is not None
    assert item.volume.to(u.mm**3).magnitude == pytest.approx(_SCALED_SHELL_VOLUME_MM3)
    assert item.surface_area is not None
    assert item.surface_area.to(u.mm**2).magnitude > 0
    assert item.mass is not None
    assert item.mass.to(u.kg).magnitude == pytest.approx(_SCALED_SHELL_VOLUME_MM3 * 1e-9 * 7850)


def test_reused_subassembly_has_one_row_for_each_world_occurrence() -> None:
    """Keep repeated subassembly contents distinct without counting their parent groups."""
    material = MaterialDefinition(id="water", properties={"density": 1 * u.g / u.cm**3})
    cube = Box(
        length=1, width=1, height=1, units=u.cm, id="cube", metadata={"material_id": material.id}
    )
    module = Assembly(id="module", children=[cube])
    model = Assembly(
        id="plant",
        children=[
            module.instance(id="a", position=(0, 0, 0)),
            module.instance(id="b", position=(20 * u.mm, 0, 0)),
        ],
    )
    manifest = build_manifest(Build123dBackend().evaluate(model), materials=[material])
    assert [row.path for row in manifest.objects] == ["plant/a/cube", "plant/b/cube"]
    assert manifest.total_mass is not None
    assert manifest.total_mass.to(u.g).magnitude == pytest.approx(2 * _VOLUME_CM3)
    assert [row["x_mm"] for row in manifest.to_rows()] == [0.0, 20.0]


def test_standalone_definition_id_is_one_hierarchy_segment() -> None:
    """Preserve a standalone ID verbatim instead of inferring tags by splitting its path."""
    cube = Box(length=1, width=1, height=1, units=u.mm, id="part/revision-A")
    result = Build123dBackend().evaluate(cube)
    (item,) = build_manifest(result).objects
    assert item.tag == item.name == "part/revision-A"
    assert item.tag_hierarchy == ("part/revision-A",)
    assert item.parent_path is None
    assert item.depth == 0


@pytest.mark.parametrize("material_id", [None, "unknown", "no-density"])
def test_missing_material_or_density_stays_unknown(material_id: str | None) -> None:
    """Never silently replace an unknown physical property with zero."""
    cube = Box(
        length=1, width=1, height=1, units=u.mm, id="cube", metadata={"material_id": material_id}
    )
    material = MaterialDefinition(id="no-density", properties={"elastic_modulus": 1 * u.GPa})
    manifest = build_manifest(Build123dBackend().evaluate(cube), materials=[material])
    (item,) = manifest.objects
    assert item.mass is None
    assert item.density is None
    assert item.issues
    assert manifest.total_mass is None
    data = json.loads(manifest.to_json())
    assert data["objects"][0]["mass"] is None
    assert not next(csv.DictReader(StringIO(manifest.to_csv())))["mass_kg"]


@pytest.mark.parametrize(
    "density",
    [1 * u.mm, -1 * u.kg / u.m**3, float("nan") * u.kg / u.m**3, float("inf") * u.kg / u.m**3],
)
def test_invalid_density_is_rejected(density: Quantity) -> None:
    """Reject invalid dimensions, negative densities, and non-finite magnitudes."""
    material = MaterialDefinition(id="material", properties={"density": density})
    cube = Box(
        length=1, width=1, height=1, units=u.mm, id="cube", metadata={"material_id": material.id}
    )
    with pytest.raises(InvalidGeometryError):
        build_manifest(Build123dBackend().evaluate(cube), materials=[material])


def test_profiles_have_unknown_volume_and_empty_assemblies_have_zero_totals() -> None:
    """Avoid interpreting a profile's area as a solid's volume."""
    material = MaterialDefinition(id="steel", properties={"density": 7850 * u.kg / u.m**3})
    profile = Circle(radius=1 * u.mm, id="circle", metadata={"material_id": material.id})
    manifest = build_manifest(Build123dBackend().evaluate(profile), materials=[material])
    assert manifest.objects[0].volume is None
    assert manifest.objects[0].mass is None
    assert manifest.total_volume is None

    empty = build_manifest(Build123dBackend().evaluate(Assembly(id="empty", children=[])))
    assert empty.objects == ()
    assert empty.total_mass is not None
    assert empty.total_mass.magnitude == 0
    assert empty.total_volume is not None
    assert empty.total_volume.magnitude == 0
    assert list(csv.DictReader(StringIO(empty.to_csv()))) == []
    assert "path" in empty.to_csv()


def test_json_csv_files_preserve_units_properties_and_quoted_names(tmp_path: Path) -> None:
    """Round-trip exported values, hierarchy, provenance, and nested metadata."""
    material = MaterialDefinition(
        id="steel",
        name="S355",
        properties={"density": 7.85 * u.g / u.cm**3, "elastic_modulus": 210 * u.GPa},
        source_uri="urn:test:steel",
        source_version="A",
    )
    cube = Box(
        length=1,
        width=1,
        height=1,
        units=u.cm,
        id="cube",
        metadata={
            "name": 'Cube, "A"\nupper',
            "material_id": material.id,
            "source": {"revision": "B"},
        },
    )
    manifest = build_manifest(Build123dBackend().evaluate(cube), materials=[material])
    json_path = manifest.write_json(tmp_path / "objects.json")
    csv_path = manifest.write_csv(tmp_path / "objects.csv")
    data = json.loads(json_path.read_text())
    (row,) = list(csv.DictReader(StringIO(csv_path.read_text())))
    assert data["objects"][0]["material"]["properties"]["elastic_modulus"] == {
        "value": 210.0,
        "unit": "gigapascal",
    }
    assert data["objects"][0]["material"]["source_uri"] == "urn:test:steel"
    assert data["objects"][0]["volume"]["unit"] == "millimeter ** 3"
    assert data["objects"][0]["name"] == row["name"] == 'Cube, "A"\nupper'
    assert float(row["mass_kg"]) == pytest.approx(_STEEL_MASS_G / 1000)
    assert json.loads(row["metadata"])["source"] == {"revision": "B"}
    assert json.loads(row["material_properties"])["density"]["value"] == pytest.approx(
        _STEEL_MASS_G
    )


def test_missing_backend_measurements_and_duplicate_material_ids_are_rejected() -> None:
    """Distinguish an unmeasured backend result from a legitimately empty assembly."""
    with pytest.raises(InvalidGeometryError, match="did not supply"):
        build_manifest(EvaluatedResult(native=None))
    result = Build123dBackend().evaluate(Assembly(id="empty", children=[]))
    material = MaterialDefinition(id="steel")
    with pytest.raises(InvalidGeometryError, match="duplicate material"):
        build_manifest(result, materials=[material, material])


def test_dataframe_export_or_actionable_optional_dependency_error() -> None:
    """Return a real DataFrame when installed and preserve a useful optional dependency error."""
    result = Build123dBackend().evaluate(Assembly(id="empty", children=[]))
    manifest = build_manifest(result)
    if find_spec("pandas") is None:
        with pytest.raises(ImportError, match="requires pandas"):
            manifest.to_dataframe()
    else:
        frame = manifest.to_dataframe()
        assert frame.empty
        assert "mass_kg" in frame.columns
        assert "tag" in frame.columns
        assert "tag_hierarchy" in frame.columns


def test_rich_material_survives_json_and_csv_and_named_density_drives_mass() -> None:
    """Use first-class density and retain the entire material in tabular exports."""
    material = MaterialDefinition(
        id="copper",
        density=8.96 * u.g / u.cm**3,
        composition=Composition(
            basis="atom", components=(CompositionComponent("Cu", "element", 1),)
        ),
        modelling=(ModellingReference(code="solver", name="Cu", library="example"),),
    )
    cube = Box(
        length=1, width=1, height=1, units=u.cm, id="cube", metadata={"material_id": material.id}
    )
    manifest = build_manifest(Build123dBackend().evaluate(cube), materials=[material])
    assert manifest.total_mass is not None
    assert manifest.total_mass.to(u.g).magnitude == pytest.approx(_COPPER_MASS_G)
    data = json.loads(manifest.to_json())["objects"][0]["material"]
    assert data == material.to_dict()
    row = next(csv.DictReader(StringIO(manifest.to_csv())))
    assert json.loads(row["material_definition"]) == data
    assert json.loads(row["material_properties"])["density"] == data["density"]


def test_state_densities_and_library_references_do_not_imply_report_density() -> None:
    """Retain null report density and state data until the caller resolves nominal density."""
    material = MaterialDefinition(
        id="external",
        density=None,
        properties={"density": None},
        initial_state=MaterialState(density=1 * u.g / u.cm**3),
        reference_state=MaterialState(density=0.9 * u.g / u.cm**3),
        modelling=(ModellingReference(code="solver", name="card", library="external"),),
    )
    cube = Box(
        length=1, width=1, height=1, units=u.cm, id="cube", metadata={"material_id": material.id}
    )
    manifest = build_manifest(Build123dBackend().evaluate(cube), materials=[material])
    assert manifest.total_mass is None
    assert manifest.objects[0].density is None
    assert manifest.objects[0].issues == ("density missing for material: external",)
    data = json.loads(manifest.to_json())["objects"][0]["material"]
    assert data["density"] is None
    assert data["properties"]["density"] is None
    assert data["initial_state"]["density"]["value"] == 1
    assert (
        json.loads(next(csv.DictReader(StringIO(manifest.to_csv())))["material_definition"]) == data
    )
