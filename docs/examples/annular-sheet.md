# Sheet with a hole

A circular outer boundary and circular hole form an annular sheet. Extruding the sheet
creates a washer while retaining correspondence to both source boundaries.

```python
"""Create a sheet with a circular hole and extrude it into a washer."""

from math import pi

from common_geometry import Circle, Extrude, Sheet
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

outer = Circle(radius=10, units=u.mm, id="washer.outer")
inner = Circle(radius=4, units=u.mm, id="washer.inner")
profile = Sheet(boundary=[outer], holes=[inner], id="washer.profile")
washer = Extrude(profile, distance=2, units=u.mm, id="washer")

result = Build123dBackend().evaluate(washer)
expected_volume = pi * (10**2 - 4**2) * 2

print(f"Washer volume:  {result.native.volume:.3f} mm³")
print(f"Expected:       {expected_volume:.3f} mm³")
print(f"Source IDs:     {', '.join(result.topology)}")
```
