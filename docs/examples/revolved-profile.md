# Revolved profile

An offset rectangle revolved around the y-axis creates a ring-shaped solid. Its evaluated
volume is compared with the Pappus centroid theorem.

```python
"""Revolve an offset rectangular profile into a ring-shaped solid."""

from math import pi

from common_geometry import Rectangle, Revolve, Translate
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

profile = Rectangle(width=2, height=4, units=u.mm, id="profile")
offset_profile = Translate(profile, (6, 0, 0), units=u.mm, id="profile.offset")
ring = Revolve(offset_profile, axis=(0, 1, 0), angle=360 * u.degree, id="ring")

result = Build123dBackend().evaluate(ring)
expected_volume = 2 * pi * 6 * (2 * 4)

print(f"Evaluated volume: {result.native.volume:.3f} mm³")
print(f"Pappus estimate:  {expected_volume:.3f} mm³")
```
