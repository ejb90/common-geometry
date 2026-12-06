# Extruded profiles

The same `Extrude` operation accepts circular, rectangular, and polygonal filled profiles.

```python
"""Extrude circular, rectangular, and polygonal profiles."""

from common_geometry import Circle, Extrude, Polygon, Rectangle
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

profiles = (
    Circle(radius=5, units=u.mm, id="circle"),
    Rectangle(width=12, height=8, units=u.mm, id="rectangle"),
    Polygon([(0, 0), (10, 0), (8, 6), (2, 6)], units=u.mm, id="polygon"),
)

backend = Build123dBackend()
for profile in profiles:
    solid = Extrude(profile, distance=3 * u.mm, id=f"{profile.id}.extrusion")
    native = backend.evaluate(solid).native
    print(f"{profile.id:9} -> volume {native.volume:8.3f} mm³")
```
