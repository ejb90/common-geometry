# Built-object manifest

Create an inventory from an evaluated model. Each row represents one placed leaf object,
with a readable name, definition and occurrence IDs, full assembly path, material properties,
measured volume and surface area, density, mass, and world position.

```python
from common_geometry.reporting import build_manifest

manifest = build_manifest(result, materials=[steel, acetal])
manifest.write_csv("objects.csv")
manifest.write_json("objects.json")
rows = manifest.to_rows()  # ordinary Python dictionaries; no pandas needed
```

The report uses the measurements attached to that evaluation. It does not re-evaluate the
recipe or depend on Python variable names. Set readable names with `name` metadata on a
part or occurrence, and supply the material records referenced by `material_id`.

Every object includes explicit location fields:

| Field | Example | Meaning |
| --- | --- | --- |
| `tag` | `"base"` | Local tag within the immediate parent |
| `tag_hierarchy` | `["machine", "module-a", "base"]` | Root ID followed by tags from outermost to innermost |
| `path` | `"machine/module-a/base"` | Rendered full location |
| `parent_path` | `"machine/module-a"` | Immediate containing assembly |
| `depth` | `2` | Number of occurrence levels below the root |

JSON and DataFrame rows contain `tag_hierarchy` as a list of strings. CSV stores that list
as a JSON-encoded cell. Python object records use an immutable tuple. A standalone part has
its definition ID as `tag`, a single-element `tag_hierarchy`, and depth zero.

## Example output

The complete example below creates a steel block and an acetal ball in a nested payload.
These are actual evaluated results, rounded here for readability:

| Name | Assembly path | Material | Volume (mm³) | Density (kg/m³) | Mass (g) | World position (mm) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Mounting block | `machine/module-a/base` | S355 steel | 1000.000000 | 7850 | 7.850000 | (0, 20, 0) |
| Acetal ball | `machine/module-a/ball` | Acetal | 113.097336 | 1410 | 0.159467 | (20, 20, 0) |

Total solid volume: **1113.097336 mm³**. Total mass: **8.009467 g**.

Both objects have `parent_path="machine/module-a"` and `depth=2`. Their positions include
both their placement inside the payload and the payload's placement in the machine.
Positions describe each occurrence origin, not its centre of mass. Rotation or translation
operations inside a part recipe remain part of its geometry, rather than its occurrence
origin.

Download the generated [CSV](../assets/data/object-manifest.csv) and
[JSON](../assets/data/object-manifest.json). These retain full numeric precision; small
floating-point differences from whole numbers are normal CAD measurement results.

=== "CSV"

    CSV uses numeric columns with units in their names. Unknown values are blank. Tag hierarchies,
    material properties, full material definitions, and object metadata are JSON-encoded cells,
    with normal CSV quoting. `material_definition` retains composition, initial/reference states, modelling references,
    and optional property groups alongside provenance.

    ```csv
    name,tag,tag_hierarchy,path,parent_path,depth,definition_id,occurrence_id,operation,material_id,material_name,volume_mm3,surface_area_mm2,density_kg_m3,mass_kg,x_mm,y_mm,z_mm,material_properties,material_definition,metadata,issues
    Mounting block,base,"[""machine"", ""module-a"", ""base""]",machine/module-a/base,machine/module-a,2,block,block-001,box,steel-s355,S355 steel,999.9999999999998,599.9999999999999,7849.999999999999,0.007849999999999998,0.0,20.0,0.0,"{""density"": {""value"": 7.85, ""unit"": ""gram / centimeter ** 3""}, ""elastic_modulus"": {""value"": 210.0, ""unit"": ""gigapascal""}}","{""id"": ""steel-s355"", ""properties"": {""density"": {""value"": 7.85, ""unit"": ""gram / centimeter ** 3""}, ""elastic_modulus"": {""value"": 210.0, ""unit"": ""gigapascal""}}, ""source_uri"": ""urn:example:materials:S355"", ""source_version"": ""rev-4"", ""name"": ""S355 steel"", ""description"": null, ""density"": null, ""initial_state"": null, ""reference_state"": null, ""state"": null, ""composition"": null, ""mechanical"": null, ""thermal"": null, ""modelling"": []}","{""name"": ""Mounting block"", ""material_id"": ""steel-s355""}",[]
    Acetal ball,ball,"[""machine"", ""module-a"", ""ball""]",machine/module-a/ball,machine/module-a,2,ball,ball-001,sphere,acetal,Acetal,113.09733552923255,113.09733552923255,1410.0,0.0001594672430962179,20.0,20.0,0.0,"{""density"": {""value"": 1410.0, ""unit"": ""kilogram / meter ** 3""}}","{""id"": ""acetal"", ""properties"": {""density"": {""value"": 1410.0, ""unit"": ""kilogram / meter ** 3""}}, ""source_uri"": null, ""source_version"": null, ""name"": ""Acetal"", ""description"": null, ""density"": null, ""initial_state"": null, ""reference_state"": null, ""state"": null, ""composition"": null, ""mechanical"": null, ""thermal"": null, ""modelling"": []}","{""name"": ""Acetal ball"", ""material_id"": ""acetal""}",[]
    ```

=== "JSON"

    JSON preserves explicit units, all supplied material properties, material source information,
    object metadata, issues, and report totals. Unknown quantities are `null`.

    ```json
    {
      "format_version": 1,
      "root_id": "machine",
      "provenance": {
        "backend": "build123d",
        "native_length_unit": "millimetre"
      },
      "object_count": 2,
      "total_volume": {
        "value": 1113.0973355292324,
        "unit": "millimeter ** 3"
      },
      "total_mass": {
        "value": 0.008009467243096216,
        "unit": "kilogram"
      },
      "objects": [
        {
          "name": "Mounting block",
          "tag": "base",
          "tag_hierarchy": [
            "machine",
            "module-a",
            "base"
          ],
          "path": "machine/module-a/base",
          "parent_path": "machine/module-a",
          "depth": 2,
          "definition_id": "block",
          "occurrence_id": "block-001",
          "operation": "box",
          "material_id": "steel-s355",
          "material": {
            "id": "steel-s355",
            "properties": {
              "density": {
                "value": 7.85,
                "unit": "gram / centimeter ** 3"
              },
              "elastic_modulus": {
                "value": 210.0,
                "unit": "gigapascal"
              }
            },
            "source_uri": "urn:example:materials:S355",
            "source_version": "rev-4",
            "name": "S355 steel",
            "description": null,
            "density": null,
            "initial_state": null,
            "reference_state": null,
            "state": null,
            "composition": null,
            "mechanical": null,
            "thermal": null,
            "modelling": []
          },
          "volume": {
            "value": 999.9999999999998,
            "unit": "millimeter ** 3"
          },
          "surface_area": {
            "value": 599.9999999999999,
            "unit": "millimeter ** 2"
          },
          "density": {
            "value": 7849.999999999999,
            "unit": "kilogram / meter ** 3"
          },
          "mass": {
            "value": 0.007849999999999998,
            "unit": "kilogram"
          },
          "position": [
            {
              "value": 0.0,
              "unit": "millimeter"
            },
            {
              "value": 20.0,
              "unit": "millimeter"
            },
            {
              "value": 0.0,
              "unit": "millimeter"
            }
          ],
          "metadata": {
            "name": "Mounting block",
            "material_id": "steel-s355"
          },
          "issues": []
        },
        {
          "name": "Acetal ball",
          "tag": "ball",
          "tag_hierarchy": [
            "machine",
            "module-a",
            "ball"
          ],
          "path": "machine/module-a/ball",
          "parent_path": "machine/module-a",
          "depth": 2,
          "definition_id": "ball",
          "occurrence_id": "ball-001",
          "operation": "sphere",
          "material_id": "acetal",
          "material": {
            "id": "acetal",
            "properties": {
              "density": {
                "value": 1410.0,
                "unit": "kilogram / meter ** 3"
              }
            },
            "source_uri": null,
            "source_version": null,
            "name": "Acetal",
            "description": null,
            "density": null,
            "initial_state": null,
            "reference_state": null,
            "state": null,
            "composition": null,
            "mechanical": null,
            "thermal": null,
            "modelling": []
          },
          "volume": {
            "value": 113.09733552923255,
            "unit": "millimeter ** 3"
          },
          "surface_area": {
            "value": 113.09733552923255,
            "unit": "millimeter ** 2"
          },
          "density": {
            "value": 1410.0,
            "unit": "kilogram / meter ** 3"
          },
          "mass": {
            "value": 0.0001594672430962179,
            "unit": "kilogram"
          },
          "position": [
            {
              "value": 20.0,
              "unit": "millimeter"
            },
            {
              "value": 20.0,
              "unit": "millimeter"
            },
            {
              "value": 0.0,
              "unit": "millimeter"
            }
          ],
          "metadata": {
            "name": "Acetal ball",
            "material_id": "acetal"
          },
          "issues": []
        }
      ]
    }
    ```

## DataFrame export

pandas is optional. For a DataFrame with the same columns as the CSV:

```python
df = manifest.to_dataframe()
print(df[["name", "tag", "tag_hierarchy", "path", "volume_mm3", "mass_kg"]])
```

`tag_hierarchy`, `material_properties`, `material_definition`, `metadata`, and `issues` remain
dictionaries or lists in the DataFrame. Use `to_rows()` for the same information without installing pandas. To run the
example and also print its DataFrame:

```bash
uv run --with pandas python examples/object_manifest.py --dataframe
```

## Complete executable example

Run from the repository root:

```bash
uv run python examples/object_manifest.py --output-dir build/manifests
```

This writes `object-manifest.csv` and `object-manifest.json` into the chosen directory and
prints the CSV and total mass. The output directory is created if needed. Running again
replaces those report files.

```python
"""Export names, hierarchy, measured geometry, materials, and masses to CSV and JSON."""

import argparse
from pathlib import Path

from common_geometry import Assembly, Box, Sphere
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.materials import MaterialDefinition
from common_geometry.reporting import build_manifest

steel = MaterialDefinition(
    id="steel-s355",
    name="S355 steel",
    properties={"density": 7.85 * u.g / u.cm**3, "elastic_modulus": 210 * u.GPa},
    source_uri="urn:example:materials:S355",
    source_version="rev-4",
)
acetal = MaterialDefinition(
    id="acetal",
    name="Acetal",
    properties={"density": 1410 * u.kg / u.m**3},
)

block = Box(
    length=1,
    width=1,
    height=1,
    units=u.cm,
    id="block",
    metadata={"name": "Mounting block", "material_id": steel.id},
)
ball = Sphere(
    radius=3 * u.mm,
    id="ball",
    metadata={"name": "Acetal ball", "material_id": acetal.id},
)
payload = Assembly(
    id="payload",
    children=[
        block.instance(id="block-001", tag="base"),
        ball.instance(id="ball-001", tag="ball", position=(20 * u.mm, 0, 0)),
    ],
)
model = Assembly(
    id="machine",
    children=[payload.instance(id="payload-001", tag="module-a", position=(0, 20 * u.mm, 0))],
)


def main() -> None:
    """Build the assembly and write reports to the requested directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("build/manifests"))
    parser.add_argument("--dataframe", action="store_true", help="Also print a pandas DataFrame")
    args = parser.parse_args()

    result = Build123dBackend().evaluate(model)
    manifest = build_manifest(result, materials=[steel, acetal])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print(manifest.write_csv(args.output_dir / "object-manifest.csv"))
    print(manifest.write_json(args.output_dir / "object-manifest.json"))
    print(manifest.to_csv(), end="")
    print(
        f"Total mass: {manifest.total_mass.to(u.g):.6f}"
        if manifest.total_mass is not None
        else "Total mass: unknown"
    )
    if args.dataframe:
        print(manifest.to_dataframe().to_string(index=False))


if __name__ == "__main__":
    main()
```

## Measurement and material rules

- The report contains leaf occurrences, including repeated copies of shared definitions.
  Parent assemblies and construction inputs such as Boolean cutters do not become extra
  rows. A single part evaluates to one row at depth zero.
- Volumes and surface areas come from the final evaluated solids, including Boolean and
  scaling operations. Profiles or other objects containing no solids have unknown volume
  and mass, and an explanatory `issues` entry.
- Mass is `density × volume`, assuming uniform density throughout each object. Supplied
  quantities can use different compatible units; CSV and DataFrame measurements use mm,
  mm², mm³, kg/m³, and kg. JSON material properties retain their authored units.
- Occurrence metadata overrides definition metadata for material IDs and names. Missing
  material records or density leave mass unknown and add an issue. Invalid density units,
  negative density, and non-finite quantities raise an error.
- Materials on parent assemblies are not inherited by their descendants. Assign materials
  to the final part definition or to its own occurrence.
- Totals sum leaf occurrences once each. They do not remove overlaps between separate
  parts. If any required measurement is unknown, the corresponding total is also unknown.
- This is a report of built geometry, separate from the recipe-persistence manifest.

See the [reporting API reference](../reference/reporting.md) for the return records and
export methods.
