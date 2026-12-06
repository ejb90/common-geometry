# common-geometry

`common-geometry` is a unit-aware, reproducible geometry layer built on and extending
[build123d](https://build123d.readthedocs.io/). build123d supplies exact CAD construction
and OpenCASCADE evaluation; `common-geometry` adds a portable recipe graph, physical units,
stable definition and occurrence identities, structured metadata, reusable assemblies,
topology semantics, persistence, and meshing integration.

**[Read the documentation](https://ejb90.github.io/common-geometry/)**

It is the project skeleton described by
[`geometry-package-implementation-brief.md`](geometry-package-implementation-brief.md).

The package intentionally keeps native build123d/OpenCASCADE and Gmsh objects out of the
portable model. build123d is the required initial CAD engine; meshing and visualization are
separate integrations. The package provides immutable recipe records, Pint-based
dimensional validation, typed facade constructors, occurrence records, adapter protocols,
and a concrete evaluator for the principal build123d primitives and operations.

## Built on build123d

This package does not replace build123d or implement another CAD kernel. Its public
constructors create backend-neutral definitions that can be inspected, validated, saved,
and eventually evaluated by a build123d adapter:

```text
common-geometry authoring API and portable model
                    ↓
          build123d adapter and operations
                    ↓
          OpenCASCADE exact geometry kernel
```

The separation allows authored units, semantic IDs, assembly references, provenance, and
boundary meaning to survive independently of transient OpenCASCADE handles. The current
vertical slice evaluates profiles, solid primitives, transforms, Booleans, extrusion,
revolution, sections, and assemblies at a fixed millimetre native scale.

See the [documentation introduction](docs/introduction.md) for the intended relationship in
more detail.

## Quick start

```bash
uv sync --extra dev --extra docs
uv run pytest
uv run ruff format --check .
uv run ruff check .
uv run mypy src
uv run ty check --error-on-warning
uv run --extra docs mkdocs build --strict
```

```python
from common_geometry import Box, Cylinder, Difference, Translate, units as u
from common_geometry.backends import Build123dBackend

body = Box(length=40, width=24, height=8, units=u.mm, id="body")
hole = Cylinder(radius=4, height=12, units=u.mm, id="hole")
left = Translate(hole, (-12, 0, 0), units=u.mm, id="left-hole")
right = Translate(hole, (12, 0, 0), units=u.mm, id="right-hole")
bracket = Difference(body, left, right, id="bracket")

result = Build123dBackend().evaluate(bracket)
print(result.native.volume)
```

## Example gallery

The documentation includes executable examples for:

- the complete primitive catalogue;
- transformations and Boolean operations;
- circular, rectangular, and polygonal extrusions;
- revolution and planar sectioning;
- sheets with holes;
- reusable and nested assemblies;
- mixed-unit evaluation; and
- validation and unsupported-capability errors;
- unit-aware material definitions and assignments;
- drawing, revision, and feature provenance; and
- solver, mesh, manufacturing, and occurrence metadata.

Start with the [examples index](docs/examples/index.md), or run a script directly:

```bash
uv run python examples/primitive_catalogue.py
uv run python examples/annular_sheet.py
uv run python examples/revolved_profile.py
```

To display an evaluated model in the VS Code **OCP CAD Viewer**, install the editor extension
and run the visualisation example with its optional Python integration:

```bash
uv run --extra vscode examples/visualise_vscode.py
```

See [Set up VS Code for visualisation](docs/guides/vscode-visualisation.md) for interpreter
selection, viewer startup, and troubleshooting.

## Layout

- `api`: public typed constructors and operations
- `model`: immutable definitions, occurrences, assemblies, and transforms
- `parameters`: the shared unit registry and dimensional validation
- `coordinates`, `metadata`, `materials`, `topology`: semantic model boundaries
- `backends`, `meshing`, `visualization`: optional integration protocols
- `persistence`: versioned manifests, migrations, and hashing
- `cli`: validation, inspection, build, and export entry points

See [`docs/architecture/overview.md`](docs/architecture/overview.md) for the dependency
direction and staged implementation plan.

The documentation site uses MkDocs and generates API pages directly from the extensive
public docstrings. Preview it from the repository root:

```bash
uv run --extra docs mkdocs serve
```

Then open <http://127.0.0.1:8000/>. Passing `--extra docs` makes the command work in a fresh
checkout without relying on a previously prepared virtual environment.

## Optional integrations

The default install includes build123d and its OpenCASCADE bindings. Add an
editor-independent browser viewer with:

```bash
uv sync --extra view
uv run ocp-viewer
```

For VS Code integration, use `uv sync --extra vscode` and separately install the **OCP CAD
Viewer** extension from the VS Code Marketplace. The Python extra cannot install an editor
extension. Gmsh and mesh exchange support use `uv sync --extra mesh`.
