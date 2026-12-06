# Evaluated assemblies

Definitions can be reused through independently placed occurrences. Assemblies preserve that
hierarchy and evaluate to native compounds without fusing their children.

```python
"""Evaluate reusable definitions, occurrences, and nested assemblies."""

from common_geometry import Assembly, Box
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

fastener = Box(length=4, width=4, height=2, units=u.mm, id="fastener")
left = fastener.instance(id="fastener.left", position=(-10 * u.mm, 0, 0))
right = fastener.instance(id="fastener.right", position=(10 * u.mm, 0, 0))
pair = Assembly(id="fastener.pair", children=[left, right])
upper_pair = pair.instance(id="fastener.pair.upper", position=(0, 15 * u.mm, 0))
model = Assembly(id="model", children=[pair, upper_pair])

result = Build123dBackend().evaluate(model)

print(f"Native solids:  {len(result.native.solids())}")
print(f"Total volume:   {sum(solid.volume for solid in result.native.solids()):.1f} mm³")
print("Occurrence locations:")
for occurrence in model.occurrences():
    position = occurrence.world_transform.translation
    x_mm = position[0].to(u.mm).magnitude
    y_mm = position[1].to(u.mm).magnitude
    print(f"  {occurrence.path.location_tag:48} ({x_mm:5.1f}, {y_mm:5.1f}) mm")
```
