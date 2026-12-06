# Visualise geometry in VS Code

The optional `vscode` extra sends evaluated build123d geometry to the **OCP CAD Viewer**
extension. The portable recipe remains the authoritative model; only `result.native` is
passed to the viewer.

## Set up the viewer

1. Install **OCP CAD Viewer** from the VS Code Marketplace.
2. Install the Python-side integration in this project:

    ```bash
    uv sync --extra vscode
    ```

3. Select the project environment through **Command Palette → Python: Select Interpreter →
   `.venv/bin/python`**.
4. Open the OCP CAD Viewer from the VS Code Activity Bar.
5. Expand **Viewer Manager** and click the start button beside the `ocp_vscode` viewer. Wait
   until it reports that the viewer is running. Merely installing the extension does not
   guarantee that its viewer process has started.
6. Run the example with VS Code's **Run Without Debugging** command, or from its integrated
   terminal:

    ```bash
    uv run --extra vscode examples/visualise_vscode.py
    ```

The completed shape appears in the viewer, where it can be rotated, sectioned, measured,
hidden, and inspected by topology type.

Try the same viewer integration with the evaluated
[material and location assembly](material-location-assembly.md) to inspect its housing,
box, and two spheres.

## Complete example

```python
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
```

The important boundary is the final pair of calls:

```python
result = Build123dBackend().evaluate(bracket)
show(result.native, names=[bracket.id], port=viewer_port)
```

`bracket` contains units, stable IDs, source links, and other portable metadata.
`result.native` is the transient build123d/OpenCASCADE object intended for visualisation,
export, or meshing.

!!! tip

    If the OCP CAD Viewer icon is absent, open the VS Code Extensions view, search for
    **OCP CAD Viewer**, install it, and reload VS Code. If the icon exists but the example
    reports that nothing is listening, return to **Viewer Manager** and start the
    `ocp_vscode` viewer explicitly. Also confirm that VS Code is using this project's
    `.venv/bin/python` interpreter.
