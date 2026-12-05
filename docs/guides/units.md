# Units and parameters

All dimensional input is resolved when a recipe is constructed. Evaluation therefore does
not depend on a mutable ambient default.

```python
from common_geometry import Line, Sphere, units as u

metric = Line((0, 0), (10, 0), units=u.cm, id="metric")
mixed = Line((0, 0), (2 * u.inch, 30 * u.mm), id="mixed")
ball = Sphere(radius=1 * u.cm, id="ball")
```

Explicit quantities keep their authored unit. The `units=` argument applies only to bare
numbers. Bare zero is accepted in a dimensional position because it is invariant under unit
conversion; other bare values require a unit context.

```python
Sphere(radius=2, id="ambiguous")  # raises InvalidGeometryError
Sphere(radius=2, units=u.mm, id="resolved")
```

See [`as_length`](../reference/units.md) for the complete validation contract.
