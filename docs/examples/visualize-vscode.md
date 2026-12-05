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

For example, the same viewer integration produced this documentation image directly from an
evaluated material-aware assembly:

![OCP CAD Viewer rendering of a transparent housing with sphere and cylinder payloads](../assets/screenshots/material-location-assembly.png)

## Complete example

```python
--8<-- "examples/visualise_vscode.py"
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
