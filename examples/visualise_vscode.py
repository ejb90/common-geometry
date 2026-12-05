"""Evaluate a recipe and display it in the VS Code OCP CAD Viewer."""

try:
    from ocp_vscode import get_port, port_check, show
except ModuleNotFoundError as error:
    message = (
        "The optional ocp-vscode package is not installed. Run this example with:\n"
        "uv run --extra vscode examples/visualise_vscode.py"
    )
    raise SystemExit(message) from error

from common_geometry import Box, Cylinder, Difference, Translate
from common_geometry import units as u
from common_geometry.backends import Build123dBackend

_VIEWER_NOT_RUNNING = """The OCP CAD Viewer is not listening.

Start it in VS Code:
1. Open this repository as a VS Code folder.
2. Select .venv/bin/python with 'Python: Select Interpreter'.
3. Open the OCP CAD Viewer from the Activity Bar.
4. In 'Viewer Manager', click the start button beside the ocp_vscode viewer.
5. Wait for the viewer to report that it is running, then run this script again.

If the OCP CAD Viewer is missing, install it from the VS Code Extensions view first."""


def _main() -> None:
    body = Box(length=60, width=30, height=8, units=u.mm, id="bracket.body")
    hole = Cylinder(radius=5, height=12, units=u.mm, id="bracket.hole")
    left_hole = Translate(hole, (-20, 0, 0), units=u.mm, id="bracket.hole.left")
    right_hole = Translate(hole, (20, 0, 0), units=u.mm, id="bracket.hole.right")
    bracket = Difference(body, left_hole, right_hole, id="bracket")

    result = Build123dBackend().evaluate(bracket)

    try:
        viewer_port = get_port()
    except RuntimeError as error:
        raise SystemExit(_VIEWER_NOT_RUNNING) from error
    if viewer_port is None or not port_check(viewer_port):
        raise SystemExit(_VIEWER_NOT_RUNNING)

    # The viewer accepts the evaluated build123d shape, not the portable recipe.
    show(result.native, names=[bracket.id], port=viewer_port)


if __name__ == "__main__":
    _main()
