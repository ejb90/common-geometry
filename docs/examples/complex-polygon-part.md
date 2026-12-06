# Complex polygonal part

This example constructs a more involved mechanical part from an irregular seven-sided
polygon:

1. Extrude the polygon into a plate.
2. Fuse a raised cylindrical boss into the plate.
3. Subtract two translated through-holes.
4. Rotate the complete result about the z-axis.
5. Assign titanium material, drawing, manufacturing, inspection, and revision metadata.
6. Place it in an assembly with the location tag `polygon-plate`.

![Isometric rendering of the irregular polygon plate with raised boss and two through-holes](../assets/screenshots/complex-polygon-part.png)

*OCP CAD Viewer rendering of the evaluated `fixture/polygon-plate` occurrence.*

```python
"""Create a rotated polygonal plate with a raised boss and through-holes."""

from common_geometry import (
    Assembly,
    Cylinder,
    Difference,
    Extrude,
    Polygon,
    Rotate,
    Translate,
    Union,
)
from common_geometry import units as u
from common_geometry.backends import Build123dBackend
from common_geometry.materials import MaterialDefinition

titanium = MaterialDefinition(
    id="material:titanium-ti6al4v",
    properties={
        "density": 4430 * u.kg / u.m**3,
        "elastic_modulus": 114 * u.GPa,
        "poisson_ratio": 0.34 * u.dimensionless,
    },
    source_uri="urn:example:materials:Ti-6Al-4V",
    source_version="rev-7",
)

vertices = [
    (-30, -18),
    (18, -18),
    (30, -8),
    (28, 16),
    (10, 25),
    (-12, 22),
    (-30, 8),
]
outline = Polygon(
    vertices,
    units=u.mm,
    id="plate.outline",
    metadata={"source:feature": "irregular seven-sided outline"},
)
plate = Extrude(outline, distance=6 * u.mm, id="plate.base")

boss = Translate(
    Cylinder(radius=8, height=8, units=u.mm, id="plate.boss.raw"),
    (0, 0, 6),
    units=u.mm,
    id="plate.boss",
)
blank = Union(plate, boss, id="plate.blank")

left_hole = Translate(
    Cylinder(radius=3, height=20, units=u.mm, id="plate.hole.left.raw"),
    (-18, -8, 3),
    units=u.mm,
    id="plate.hole.left",
)
right_hole = Translate(
    Cylinder(radius=3, height=20, units=u.mm, id="plate.hole.right.raw"),
    (18, -8, 3),
    units=u.mm,
    id="plate.hole.right",
)
machined = Difference(blank, left_hole, right_hole, id="plate.machined")
rotated = Rotate(
    machined,
    angle=12 * u.degree,
    axis=(0, 0, 1),
    id="plate.finished",
    metadata={
        "material_id": titanium.id,
        "source:drawing": "POLYGON-PLATE-207",
        "source:revision": "D",
        "manufacturing:processes": ["waterjet", "milling", "drilling"],
    },
)

plate_instance = rotated.instance(
    id="plate-occurrence-01",
    tag="polygon-plate",
    metadata={"inspection:status": "accepted", "inspection:serial": "PP-0001"},
)
model = Assembly(id="fixture", children=[plate_instance])
result = Build123dBackend().evaluate(model)
native_plate = result.topology["fixture/polygon-plate"][0]

print(f"Polygon vertices: {len(vertices)}")
print(f"Finished volume:  {native_plate.volume:.3f} mm³")
print(f"Faces:            {len(native_plate.faces())}")
print(f"Location:         {model.occurrences()[0].path.location_tag}")
print(f"Material:         {model.occurrences()[0].effective_metadata['material_id']}")
```

Run it from the repository root:

```bash
uv run examples/complex_polygon_part.py
```

The evaluated topology is available under the complete occurrence path
`fixture/polygon-plate`.
