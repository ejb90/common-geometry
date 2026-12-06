# Mixed units

The mixed-units example demonstrates explicit quantities, constructor unit contexts, and
conversion at inspection time.

```python
"""Demonstrate explicit quantities and constructor unit contexts."""

from common_geometry import Line, Sphere
from common_geometry import units as u

metric = Line((0, 0), (10, 0), units=u.cm, id="metric")
mixed = Line((0, 0), (2 * u.inch, 30 * u.mm), id="mixed")
ball = Sphere(radius=1, units=u.inch, id="ball")

print(metric.parameters["end"])
print(mixed.parameters["end"][0].to(u.mm))
print(ball.parameters["radius"].to(u.cm))
```
