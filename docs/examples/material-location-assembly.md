# Material and location assembly

This example places three payload solids inside a hollow box housing:

- a circle is clipped to a semicircle and revolved into a sphere;
- a copper box sits to its right;
- a third object is an explicit `Sphere`, placed off axis at `(0, 7, 4)` mm; and
- an outer and inner box are subtracted to make the housing.

Steel, acetal, and copper are represented by separate unit-aware `MaterialDefinition`
records. The resulting geometry references those records through `material_id` metadata.
The payload is a reusable nested assembly with explicit `sphere-left`, `box-right`, and
`sphere-off-axis` location tags. The two spheres share the acetal material, while the housing
uses steel. All three payload objects fit within the housing without overlapping each other.

```python
"""Build a material-aware housing containing a revolved sphere, box, and explicit sphere."""

from common_geometry import (
    Assembly,
    Box,
    Circle,
    Difference,
    Intersection,
    Rectangle,
    Revolve,
    Sphere,
    Translate,
)
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.materials import MaterialDefinition

steel = MaterialDefinition(
    id="material:steel-s355",
    properties={"density": 7850 * u.kg / u.m**3, "elastic_modulus": 210 * u.GPa},
    source_uri="urn:example:materials:S355",
    source_version="rev-4",
)
polymer = MaterialDefinition(
    id="material:polymer-acetal",
    properties={"density": 1410 * u.kg / u.m**3, "elastic_modulus": 3.1 * u.GPa},
    source_uri="urn:example:materials:acetal",
    source_version="2026-02",
)
copper = MaterialDefinition(
    id="material:copper-c110",
    properties={"density": 8960 * u.kg / u.m**3},
    source_uri="urn:example:materials:C110",
    source_version="2025-09",
)

# A circular profile supplies the revolved sphere.
circle = Circle(
    radius=5,
    units=u.mm,
    id="profile.circle",
    metadata={"source:feature": "shared-circle", "source:drawing": "DEMO-100-A"},
)

# Clip the circle to its right half, then revolve the semicircle about its diameter.
clip = Translate(
    Rectangle(width=5, height=10, units=u.mm, id="profile.clip"),
    (2.5, 0, 0),
    units=u.mm,
    id="profile.clip.positioned",
)
semicircle = Intersection(circle, clip, id="profile.semicircle")
sphere = Revolve(
    semicircle,
    axis=(0, 1, 0),
    id="payload.sphere",
    metadata={"material_id": polymer.id, "source:operation": "revolve semicircle"},
)

# Use a copper box as the second payload object.
box = Box(
    length=10,
    width=8,
    height=8,
    units=u.mm,
    id="payload.box",
    metadata={"material_id": copper.id},
)

# Author the third payload object directly rather than revolving another profile.
off_axis_sphere = Sphere(
    radius=3,
    units=u.mm,
    id="payload.sphere.explicit",
    metadata={"material_id": polymer.id},
)

sphere_instance = sphere.instance(
    id="sphere-occurrence",
    tag="sphere-left",
    position=(-12 * u.mm, 0, 0),
    metadata={"inspection:serial": "SPHERE-001"},
)
box_instance = box.instance(
    id="box-occurrence",
    tag="box-right",
    position=(8 * u.mm, 0, 0),
    metadata={"inspection:serial": "BOX-001"},
)
off_axis_sphere_instance = off_axis_sphere.instance(
    id="sphere-off-axis-occurrence",
    tag="sphere-off-axis",
    position=(0, 7 * u.mm, 4 * u.mm),
    metadata={"inspection:serial": "SPHERE-002"},
)
payload = Assembly(
    id="payload-definition",
    children=[sphere_instance, box_instance, off_axis_sphere_instance],
    metadata={"assembly:role": "internal payload"},
)

# Subtract an inner box to produce a closed housing around the payload.
outer_box = Box(length=60, width=30, height=24, units=u.mm, id="housing.outer")
inner_box = Box(length=54, width=24, height=20, units=u.mm, id="housing.inner")
housing = Difference(
    outer_box,
    inner_box,
    id="housing",
    metadata={
        "material_id": steel.id,
        "source:drawing": "DEMO-100-A",
        "manufacturing:process": "fabricated shell",
    },
)

model = Assembly(
    id="demo-system",
    children=[housing, payload],
    metadata={"project:code": "CIRCLE-BOX-DEMO", "source:revision": "A"},
)
result = Build123dBackend().evaluate(model)

print(f"Native solids: {len(result.native.solids())}")
print("Occurrence locations and materials:")
for occurrence in model.occurrences():
    material_id = occurrence.effective_metadata.get("material_id", "assembly/no material")
    print(f"  {occurrence.path.location_tag:48} {material_id}")

sphere_native = result.topology["demo-system/payload-definition/sphere-left"][0]
box_native = result.topology["demo-system/payload-definition/box-right"][0]
off_axis_sphere_native = result.topology["demo-system/payload-definition/sphere-off-axis"][0]
print(f"Revolved sphere volume: {sphere_native.volume:.3f} mm³")
print(f"Box volume:             {box_native.volume:.3f} mm³")
print(f"Explicit sphere volume: {off_axis_sphere_native.volume:.3f} mm³")
```

Run it from the repository root:

```bash
uv run examples/material_location_assembly.py
```

Its occurrence traversal produces paths such as:

```text
demo-system/housing
demo-system/payload-definition
demo-system/payload-definition/sphere-left
demo-system/payload-definition/box-right
demo-system/payload-definition/sphere-off-axis
```

The example explicitly attaches material metadata to operation results because metadata is
not silently inherited through revolution or Boolean operations.
