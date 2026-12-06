# Boolean operations

Two overlapping boxes make the volume effects of union, difference, and intersection easy
to compare.

```python
"""Compare union, difference, and intersection operations."""

from common_geometry import Box, Difference, Intersection, Translate, Union
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

left = Box(length=10, width=10, height=10, units=u.mm, id="left")
right_source = Box(length=10, width=10, height=10, units=u.mm, id="right.source")
right = Translate(right_source, (5, 0, 0), units=u.mm, id="right")

recipes = (
    Union(left, right, id="union"),
    Difference(left, right, id="difference"),
    Intersection(left, right, id="intersection"),
)

backend = Build123dBackend()
for recipe in recipes:
    result = backend.evaluate(recipe)
    print(f"{recipe.operation:12} volume = {result.native.volume:.1f} mm³")
```
