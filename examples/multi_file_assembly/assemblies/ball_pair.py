"""Import parts and place two occurrences of one ball on a shared base."""

from common_geometry import Assembly
from common_geometry import units as u
from examples.multi_file_assembly.parts import ball, base

ball_pair = Assembly(
    id="assembly.ball-pair",
    children=[
        base.instance(id="pair-base", tag="base"),
        ball.instance(id="pair-left-ball", tag="left-ball", position=(-12 * u.mm, 0, 6 * u.mm)),
        ball.instance(id="pair-right-ball", tag="right-ball", position=(12 * u.mm, 0, 6 * u.mm)),
    ],
)
