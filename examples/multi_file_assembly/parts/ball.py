"""Define one reusable ball in its local coordinate system."""

from common_geometry import Sphere
from common_geometry import units as u

ball = Sphere(radius=4 * u.mm, id="part.ball")
