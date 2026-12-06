# Panel recipe

This example builds an explicit four-edge sheet, extrudes it, and groups it with reusable
sphere occurrences.

```python
"""Small backend-free authoring example."""

from common_geometry import Assembly, Extrude, Line, Sheet, Sphere
from common_geometry import units as u

bottom = Line((0, 0), (40, 0), units=u.mm, id="panel.bottom")
right = Line((40, 0), (40, 20), units=u.mm, id="panel.right")
top = Line((40, 20), (0, 20), units=u.mm, id="panel.top")
left = Line((0, 20), (0, 0), units=u.mm, id="panel.left")

profile = Sheet(
    boundary=[bottom, right, top, left],
    id="panel.profile",
    metadata={"references": ["drawing:A"]},
)
panel = Extrude(profile, distance=5 * u.mm, id="panel")

ball = Sphere(radius=1 * u.cm, id="ball", metadata={"material_id": "steel"})
ball2 = ball.instance(id="ball2", position=(3 * u.cm, 0, 0))
subassembly = Assembly(id="group", children=[ball, ball2])
model = Assembly(id="model", children=[panel, subassembly])

print(model)
```
