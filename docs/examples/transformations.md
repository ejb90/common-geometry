# Transformations

Transformation recipes compose without modifying the source definition. This example chains
translation, rotation, mirroring, and uniform scaling before evaluating once.

```python
"""Compose translations, rotations, mirrors, and uniform scales."""

from common_geometry import Box, Mirror, Rotate, Scale, Translate
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

source = Box(length=20, width=10, height=4, units=u.mm, id="source")
moved = Translate(source, (30, 0, 5), units=u.mm, id="moved")
rotated = Rotate(moved, angle=45 * u.degree, axis=(0, 0, 1), id="rotated")
mirrored = Mirror(rotated, normal=(1, 0, 0), id="mirrored")
scaled = Scale(mirrored, factor=1.5, id="scaled")

result = Build123dBackend().evaluate(scaled)
centre = result.native.bounding_box().center()

print(f"Original volume: {20 * 10 * 4:.1f} mm³")
print(f"Scaled volume:   {result.native.volume:.1f} mm³")
print(f"Final centre:    ({centre.X:.3f}, {centre.Y:.3f}, {centre.Z:.3f}) mm")
print(f"Recipe depth:    {len(result.topology)} definitions")
```
