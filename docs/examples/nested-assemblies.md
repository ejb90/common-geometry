# Nested assemblies

This example repeats one definition and then repeats the resulting assembly.

```python
"""Demonstrate repeated definitions and nested assembly occurrences."""

from common_geometry import Assembly, Sphere
from common_geometry import units as u

ball = Sphere(radius=10 * u.mm, id="ball")
ball2 = ball.instance(id="ball2", position=(30 * u.mm, 0, 0))
balls = Assembly(id="balls", children=[ball, ball2])
balls2 = balls.instance(id="balls2", position=(0, 50 * u.mm, 0))
model = Assembly(id="model", children=[balls, balls2])

print(model)
```
