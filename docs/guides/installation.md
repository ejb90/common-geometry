# Installation

## Core package and CAD engine

The default installation includes build123d and its OpenCASCADE Python bindings because
build123d is the initial evaluation backend:

```bash
uv sync
```

The portable recipe model never stores native handles, but a normal installation can still
evaluate recipes without requiring another package-selection step.

## Browser viewer

The editor-independent viewer is an optional integration:

```bash
uv sync --extra view
uv run ocp-viewer
```

Open the address printed by `ocp-viewer`, normally <http://127.0.0.1:3939/>.

## VS Code viewer

The VS Code integration has two parts:

1. Install the **OCP CAD Viewer** extension from the VS Code Marketplace.
2. Install its Python transport in this environment:

```bash
uv sync --extra vscode
```

The `vscode` extra cannot install the editor extension itself. It only provides the
`ocp_vscode` Python package used to send evaluated objects to the extension.

Follow [Set up VS Code for visualisation](vscode-visualisation.md) to select the project
interpreter, start the viewer, check the connection, and troubleshoot common problems.

## Meshing

Install Gmsh and meshio support separately:

```bash
uv sync --extra mesh
```
