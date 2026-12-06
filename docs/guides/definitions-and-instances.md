# Definitions and instances

A definition describes geometry once. An instance is an occurrence with its own stable ID,
sibling-local location tag, parent-relative placement, and metadata. Python assignment
creates only an alias; use `.instance()` to create another occurrence.

```python
from common_geometry import Assembly, Sphere, units as u

ball = Sphere(radius=10 * u.mm, id="ball")
ball2 = ball.instance(id="ball2-record", tag="ball-2", position=(30 * u.mm, 0, 0))
balls = Assembly(id="balls", children=[ball, ball2])
balls2 = balls.instance(id="balls2-record", tag="upper", position=(0, 50 * u.mm, 0))
model = Assembly(id="model", children=[balls, balls2])
```

The unique direct child `balls` is normalized into an identity-placement instance with local
tag `balls`. Repeating a direct definition is rejected because the library cannot invent
meaningful tags; create explicit instances for every repeated occurrence.

Assemblies preserve hierarchy. They do not fuse bodies or imply contact, partitioning, or a
conformal mesh. See [hierarchical locations](hierarchical-locations.md) for traversal and
complete occurrence paths.

Definitions can live in separate Python modules and be imported wherever they are needed.
See [objects across files](../examples/objects-across-files.md) for a complete directory
layout with part files, package exports, nested assemblies, and an executable entry point.
