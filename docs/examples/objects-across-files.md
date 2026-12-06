# Objects across files

Use normal Python packages to organise geometry. Each part file exports a definition;
subassembly files import those definitions and create placed instances; a top-level model
imports the subassemblies. The same part can be imported into several models.

## Directory layout

All paths below are relative to the repository root:

| File | Purpose |
| --- | --- |
| `examples/__init__.py` | Makes the examples directory a package |
| `examples/multi_file_assembly/__init__.py` | Makes this model directory a package |
| `examples/multi_file_assembly/parts/__init__.py` | Exports the reusable parts |
| `examples/multi_file_assembly/parts/ball.py` | Sphere definition |
| `examples/multi_file_assembly/parts/base.py` | Box definition |
| `examples/multi_file_assembly/assemblies/__init__.py` | Makes the subassembly directory a package |
| `examples/multi_file_assembly/assemblies/ball_pair.py` | Base with two ball occurrences |
| `examples/multi_file_assembly/model.py` | Two occurrences of the complete subassembly |
| `examples/multi_file_assembly/__main__.py` | Evaluates and inspects the model |

The `__init__.py` files can be empty unless they export objects, as `parts/__init__.py`
does below. Give files and directories valid Python names, using underscores rather than
hyphens.

## Complete source files

### `parts/ball.py`

Define a reusable sphere in its own file.

```python
"""Define one reusable ball in its local coordinate system."""

from common_geometry import Sphere
from common_geometry import units as u

ball = Sphere(radius=4 * u.mm, id="part.ball")
```

### `parts/base.py`

Define the box independently of its eventual placement.

```python
"""Define a base independently of any assembly placement."""

from common_geometry import Box
from common_geometry import units as u

base = Box(length=50, width=24, height=4, units=u.mm, id="part.base")
```

### `parts/__init__.py`

Re-export the parts so consumers can import both from the package.

```python
"""Part definitions exported for use by subassemblies and other models."""

from examples.multi_file_assembly.parts.ball import ball
from examples.multi_file_assembly.parts.base import base

__all__ = ["ball", "base"]
```

### `assemblies/ball_pair.py`

Import those parts and make two explicitly placed occurrences of the same ball definition.

```python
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
```

### `model.py`

Import the subassembly into another file and place two occurrences of it.

```python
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
```

### `__main__.py`

Keep CAD evaluation and printing in the executable entry point. Importing a part or model does not evaluate CAD or print output.

```python
"""Evaluate the multi-file model when run as a Python module."""

from common_geometry.backends import Build123dBackend
from examples.multi_file_assembly.model import model


def main() -> None:
    """Build the CAD result and print the complete occurrence paths."""
    result = Build123dBackend().evaluate(model)
    print(f"Native solids: {len(result.native.solids())}")
    for occurrence in model.occurrences():
        print(occurrence.path.location_tag)


if __name__ == "__main__":
    main()
```

## Run the package

Run from the repository root so Python can find the `examples` package:

```bash
uv run python -m examples.multi_file_assembly
```

Python runs `__main__.py`. The result contains six solids: two bases and four balls.
Occurrence paths retain the complete hierarchy:

```text
Native solids: 6
multi-file-system/front
multi-file-system/front/base
multi-file-system/front/left-ball
multi-file-system/front/right-ball
multi-file-system/rear
multi-file-system/rear/base
multi-file-system/rear/left-ball
multi-file-system/rear/right-ball
```

Use the same imports in another file run from the repository root:

```python
from examples.multi_file_assembly.parts import ball
from examples.multi_file_assembly.model import model
```

Importing `ball` returns the shared immutable definition. Assignment or another import
does not create a new placed occurrence; call `.instance()` with an explicit ID, tag, and
position. The left and right balls share one definition, and the front and rear pairs share
one assembly definition. Their world positions combine the part placement with the parent
assembly placement.

Keep imports flowing from parts to subassemblies to the complete model. Part modules should
not import the model that uses them, because that creates circular imports. Keep reusable
modules free of viewer startup, CAD evaluation, and printing at import time.

For your own project, use a package name such as `machine_model` in place of
`examples.multi_file_assembly`. Run `python -m machine_model` from its parent directory, or
package and install it to import it from other projects. No `sys.path` changes are needed.

## Python versions

This package layout uses ordinary Python imports and syntax compatible with Python
3.12–3.15. Running the complete CAD example currently requires Python 3.12–3.14:
[build123d declares Python support below 3.15](https://pypi.org/project/build123d/0.13.0/).
Python 3.15 cannot currently install the project's required CAD dependency. The CI syntax
check covers 3.15, while runtime checks execute the complete example on supported versions.
