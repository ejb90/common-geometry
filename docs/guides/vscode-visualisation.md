# Set up VS Code for visualisation

Use the **OCP CAD Viewer** extension to inspect evaluated `common-geometry` models inside
VS Code. The integration has two parts: the editor extension displays the model, while the
optional `ocp_vscode` Python package sends evaluated OpenCASCADE objects to it.

## Install the viewer and Python integration

1. Open this repository as a folder in VS Code.
2. In the **Extensions** view, install **OCP CAD Viewer** and **Python**.
3. From the repository root, prepare the project environment:

    ```bash
    uv sync --extra vscode
    ```

4. Open the Command Palette and run **Python: Select Interpreter**. Select the interpreter
   in this repository:

    - macOS and Linux: `.venv/bin/python`
    - Windows: `.venv\Scripts\python.exe`

The `vscode` extra installs the Python transport only. It cannot install or start the VS
Code extension.

## Start the viewer

1. Select **OCP CAD Viewer** in the VS Code Activity Bar.
2. Expand **Viewer Manager**.
3. Click the start button beside the `ocp_vscode` viewer.
4. Wait until the viewer reports that it is running.

The extension must be running before a Python process can send geometry to it. Installing
the extension or opening its panel does not start the viewer automatically in every setup.

## Check the setup

Run the repository example from VS Code's integrated terminal:

```bash
uv run --extra vscode examples/visualise_vscode.py
```

The bracket should appear in the OCP CAD Viewer. Use the viewer controls to rotate, hide,
section, measure, and inspect its topology. See the
[VS Code visualisation example](../examples/visualize-vscode.md) for the complete source and
an explanation of the boundary between a portable recipe and the native displayed shape.

## Use the viewer in another script

Evaluate the recipe first, then pass the backend's native result to `show`:

```python
from ocp_vscode import show

from common_geometry import Box, units as u
from common_geometry.backends import Build123dBackend

model = Box(length=40, width=20, height=10, units=u.mm, id="box")
result = Build123dBackend().evaluate(model)

show(result.native, names=[model.id])
```

Keep viewer calls at the application boundary. The portable `model` retains units, IDs,
and metadata; `result.native` is the transient build123d/OpenCASCADE object that the viewer
understands.

## Troubleshooting

### The OCP CAD Viewer icon is missing

Confirm that **OCP CAD Viewer** is installed and enabled for this VS Code workspace, then
reload the VS Code window.

### `ocp_vscode` cannot be imported

Run `uv sync --extra vscode` from the repository root. Also confirm that VS Code has
selected this repository's `.venv` interpreter rather than a global Python installation.

### The example says that the viewer is not listening

Return to **Viewer Manager**, start the `ocp_vscode` viewer, and wait for its running status
before rerunning the script. If it was already running, stop and restart it once.

### The script runs but the expected model is not visible

Bring the OCP CAD Viewer panel into view and use its fit-all control. Check Viewer Manager
for connection errors, especially after reloading VS Code or changing interpreters.
