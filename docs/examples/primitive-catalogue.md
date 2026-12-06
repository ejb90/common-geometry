# Primitive catalogue

Evaluate the principal filled profiles and solid primitives, then inspect their areas and
volumes in the backend's fixed millimetre convention.

```python
"""Evaluate the principal profile and solid primitive recipes."""

from common_geometry import Box, Circle, Cone, Cylinder, Ellipse, Polygon, Rectangle, Sphere, Torus
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

backend = Build123dBackend()

profiles = (
    Circle(radius=5, units=u.mm, id="circle"),
    Ellipse(x_radius=8, y_radius=4, units=u.mm, id="ellipse"),
    Rectangle(width=12, height=7, units=u.mm, id="rectangle"),
    Polygon([(0, 0), (10, 0), (5, 8)], units=u.mm, id="triangle"),
)

solids = (
    Box(length=10, width=8, height=6, units=u.mm, id="box"),
    Cylinder(radius=4, height=10, units=u.mm, id="cylinder"),
    Cone(bottom_radius=5, top_radius=2, height=10, units=u.mm, id="frustum"),
    Sphere(radius=5, units=u.mm, id="sphere"),
    Torus(major_radius=8, minor_radius=2, units=u.mm, id="torus"),
)

for profile in profiles:
    native = backend.evaluate(profile).native
    print(f"{profile.id:10} area = {native.area:8.3f} mm²")

for solid in solids:
    native = backend.evaluate(solid).native
    print(f"{solid.id:10} volume = {native.volume:8.3f} mm³")
```
