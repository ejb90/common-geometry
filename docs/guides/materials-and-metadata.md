# Materials and metadata

`common-geometry` separates physical properties from portable semantic annotations.

## Physical material records

Use `MaterialDefinition` for unit-bearing properties and their provenance:

```python
from common_geometry import Sphere, units as u
from common_geometry.materials import MaterialDefinition

steel = MaterialDefinition(
    id="material:steel-s355",
    name="S355 steel",
    properties={
        "density": 7850 * u.kg / u.m**3,
        "elastic_modulus": 210 * u.GPa,
        "poisson_ratio": 0.3 * u.dimensionless,
    },
    source_uri="urn:example:material-datasheet:S355",
    source_version="rev-4",
)

body = Sphere(
    radius=10 * u.mm,
    id="body",
    metadata={"material_id": steel.id},
)
```

The material source describes where the property values came from. It is distinct from the
geometry source, such as a drawing or imported CAD model.

## Portable metadata

Definition, operation, assembly, and occurrence metadata must be JSON-compatible. Nested
dictionaries and lists are supported:

```python
metadata = {
    "source": {
        "uri": "urn:example:drawing:VESSEL-201",
        "revision": "B",
        "feature": "pressure shell",
    },
    "material_id": "material:steel-s355",
    "solver:region": "pressure-vessel",
    "requirements": ["REQ-10", "REQ-12"],
}
```

Use namespaced keys such as `solver:boundary`, `mesh:target_size_mm`, and
`manufacturing:serial` for extension data. Reserve simple core keys such as `material_id` and
`source` for shared conventions.

## Put metadata at the right level

| Level | Suitable information |
| --- | --- |
| Definition | Material assignment, design source, semantic role |
| Operation | Manufacturing feature ID, operation source, result classification |
| Boundary curve | Boundary condition, named edge, mesh intent |
| Occurrence | Serial number, batch, inspection state, placement-specific override |
| Assembly | Project, analysis case, bill-of-material context |

Metadata is not silently inherited through geometry operations. Assign result-level metadata
explicitly when an extrusion, Boolean, or other operation should carry a material or source
reference. This avoids silently selecting a material when combining incompatible bodies.

See the complete [material assignment](../examples/material-assignment.md),
[source provenance](../examples/source-provenance.md), and
[semantic metadata](../examples/semantic-metadata.md) examples.

## Report built objects

After CAD evaluation, create an inventory from the measured leaf occurrences:

```python
from common_geometry.backends import Build123dBackend
from common_geometry.reporting import build_manifest

result = Build123dBackend().evaluate(body)
manifest = build_manifest(result, materials=[steel])
manifest.write_csv("objects.csv")
manifest.write_json("objects.json")
```

Set `metadata={"name": "Pump casing", "material_id": steel.id}` on a part for a readable
object name. Occurrences can override both keys. Names otherwise fall back to local location
tags. Physical properties are resolved from the supplied material catalogue; missing density
leaves mass unknown. The [complete manifest example](../examples/object-manifest.md) includes
actual CSV and JSON output, hierarchy columns, and optional pandas DataFrame export.
