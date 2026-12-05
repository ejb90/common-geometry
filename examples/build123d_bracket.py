"""Evaluate a unit-aware bracket recipe with the build123d backend."""

from common_geometry import Box, Cylinder, Difference, Translate
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

body = Box(length=40, width=24, height=8, units=u.mm, id="bracket.body")
hole = Cylinder(radius=4 * u.mm, height=12 * u.mm, id="bracket.hole")
left_hole = Translate(hole, (-12, 0, 0), units=u.mm, id="bracket.hole.left")
right_hole = Translate(hole, (12, 0, 0), units=u.mm, id="bracket.hole.right")
bracket = Difference(body, left_hole, right_hole, id="bracket")

result = Build123dBackend().evaluate(bracket)
print(f"Volume: {result.native.volume:.3f} mm³")
print(f"Recipe IDs: {', '.join(result.topology)}")
