# Planar sectioning

This example intersects a translated cylinder with a plane and compares the resulting area
with the analytic circle area.

```python
"""Take planar sections through a translated cylinder."""

from math import pi

from common_geometry import Cylinder, Section, Translate
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

cylinder = Cylinder(radius=6, height=20, units=u.mm, id="cylinder")
moved = Translate(cylinder, (0, 0, 10), units=u.mm, id="cylinder.positioned")
midplane = Section(moved, origin=(0, 0, 10), normal=(0, 0, 1), units=u.mm, id="midplane")

result = Build123dBackend().evaluate(midplane)

print(f"Section area:    {result.native.area:.3f} mm²")
print(f"Expected area:   {pi * 6**2:.3f} mm²")
print(f"Section edges:   {len(result.native.edges())}")
```
