"""Import a subassembly and reuse it twice in the complete model."""

from common_geometry import Assembly
from common_geometry import units as u
from examples.multi_file_assembly.assemblies.ball_pair import ball_pair

model = Assembly(
    id="multi-file-system",
    children=[
        ball_pair.instance(id="front-pair", tag="front", position=(0, -20 * u.mm, 0)),
        ball_pair.instance(id="rear-pair", tag="rear", position=(0, 20 * u.mm, 0)),
    ],
)
