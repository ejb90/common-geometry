# Material assignment

Physical material properties carry units and provenance in a `MaterialDefinition`. Geometry
references that record by stable `material_id`, keeping the recipe JSON-compatible and
avoiding duplicated property values.

```python
"""Define a unit-aware material and assign it to geometry by stable ID."""

from common_geometry import Box
from common_geometry import units as u
from common_geometry.materials import MaterialDefinition

aluminium_6061_t6 = MaterialDefinition(
    id="material:aluminium-6061-t6",
    properties={
        "density": 2.70 * u.g / u.cm**3,
        "elastic_modulus": 68.9 * u.GPa,
        "poisson_ratio": 0.33 * u.dimensionless,
        "thermal_conductivity": 167 * u.watt / (u.metre * u.kelvin),
    },
    source_uri="https://example.org/materials/aluminium-6061-t6",
    source_version="2026-01",
)

bracket = Box(
    length=80,
    width=40,
    height=8,
    units=u.mm,
    id="bracket",
    metadata={
        "material_id": aluminium_6061_t6.id,
        "manufacturing:process": "CNC milling",
        "manufacturing:finish": "clear anodised",
    },
)

density = aluminium_6061_t6.properties["density"].to(u.kg / u.m**3)
print(f"Geometry material: {bracket.metadata['material_id']}")
print(f"Density:           {density:.0f}")
print(f"Property source:   {aluminium_6061_t6.source_uri}")
print(f"Source version:    {aluminium_6061_t6.source_version}")
```

!!! important

    Do not put Pint quantities directly in `metadata`. Store them in a material record and
    place only the material ID in geometry metadata.
