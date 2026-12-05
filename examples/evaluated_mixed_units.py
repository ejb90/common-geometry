"""Mix compatible units and evaluate at the millimetre backend boundary."""

from common_geometry import Box
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

block = Box(
    length=2 * u.inch,
    width=5 * u.cm,
    height=10 * u.mm,
    id="mixed-unit.block",
)

result = Build123dBackend().evaluate(block)
box = result.native.bounding_box()

print(f"Native size:    {box.size.X:.1f} x {box.size.Y:.1f} x {box.size.Z:.1f} mm")
print(f"Native unit:    {result.provenance['native_length_unit']}")
print(f"Authored unit:  {block.parameters['length'].units}")
