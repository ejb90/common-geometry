"""Define a base independently of any assembly placement."""

from common_geometry import Box
from common_geometry import units as u

base = Box(length=50, width=24, height=4, units=u.mm, id="part.base")
