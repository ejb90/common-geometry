# Adding CAD and meshing backends

`common-geometry` separates portable recipes from native CAD and mesh objects. A backend
must consume immutable definitions without adding native handles to them. Native objects
belong only in evaluation results and mesh artifacts.

The project currently uses Python structural protocols. There is no global plugin registry:
callers instantiate the adapter they want and pass models to it directly.

```python
from my_geometry_backend import MyCadBackend

result = MyCadBackend().evaluate(model)
```

The relevant contracts are generated in the [adapter API reference](../reference/adapters.md).

## CAD backend contract

A CAD adapter implements `common_geometry.backends.Backend`:

```python
from common_geometry.backends import BackendCapabilities, EvaluatedResult
from common_geometry.model import AssemblyDefinition, Definition


class MyCadBackend:
    name = "my-cad-kernel"
    capabilities = BackendCapabilities(
        operations=frozenset({"box", "cylinder", "translate", "union"}),
        embedding_dimensions=frozenset({3}),
        supports_topology_history=False,
    )

    def evaluate(
        self,
        model: Definition | AssemblyDefinition,
    ) -> EvaluatedResult: ...
```

The protocol is structural, so inheritance from a package base class is not required. Under
strict type checking, this assignment verifies conformance:

```python
from common_geometry.backends import Backend

backend: Backend = MyCadBackend()
```

### Declare exact capabilities

`BackendCapabilities.operations` contains portable operation names such as `box`, `extrude`,
and `difference`. Declare only operations that have a deliberate implementation.

An unsupported operation must raise `UnsupportedCapabilityError`. Never silently replace it
with a bounding box, tessellation, simplified primitive, or another approximation. If an
adapter intentionally supports an approximate mode, expose it through an explicit adapter
configuration and report it in diagnostics and provenance.

The operation strings currently produced by the public API can be inspected in
`common_geometry.api`. The build123d adapter is the executable reference for their parameter
shapes, but alternative backends should depend on the portable records rather than importing
private build123d-adapter helpers.

### Convert units at one boundary

Recipe dimensions are Pint quantities. Choose one documented native length unit and convert
every dimensional value immediately before calling the kernel:

```python
from common_geometry.parameters import Quantity, units


def native_length(value: Quantity) -> float:
    return float(value.to(units.mm).magnitude)
```

Do not strip units earlier or consult a mutable ambient unit setting during evaluation.
Record the convention in provenance:

```python
provenance = {
    "backend": "my-cad-kernel",
    "backend_version": kernel_version,
    "native_length_unit": "millimetre",
}
```

Angles and dimensionless scale factors need their own conversions. Do not treat them as
lengths simply because the native API accepts floats.

### Evaluate recipe graphs recursively

A `Definition` contains:

- `operation`: the portable operation name;
- `parameters`: validated operation parameters;
- `inputs`: source definitions for construction operations; and
- `metadata`: portable semantic information.

Evaluate inputs before their consumer and retain source correspondence. Recipes may share
the same input definition, so an adapter may cache evaluation by definition identity when
the kernel result is immutable or safely copied.

Do not mutate a cached native object when applying an occurrence transform. Reuse can place
the same definition at several world locations.

### Preserve assembly locations

Assembly children are normalized `Instance` records. Each instance has a sibling-local
`tag`, while `AssemblyDefinition.occurrences()` derives complete paths such as:

```text
plant/skid-a/pump-1
plant/skid-b/pump-1
```

Backend topology correspondence should use complete occurrence paths for placed assembly
objects. A flat instance ID is insufficient because the same nested assembly definition can
appear below several parents.

The adapter must compose parent-relative transforms into world placement. The present model
supports translations; future rotation support must be added to the portable `Transform`
before adapters invent backend-specific occurrence rotations.

Assemblies are non-fusing groups. Evaluating an assembly must not imply Boolean fusion,
contact, partitioning, or a conformal mesh.

### Return correspondence and provenance

`EvaluatedResult` contains four channels:

| Field | Required meaning |
| --- | --- |
| `native` | Root native kernel object or native assembly/compound |
| `topology` | Portable definition IDs and occurrence paths mapped to native handles |
| `diagnostics` | Non-fatal warnings and explicit approximation notices |
| `provenance` | Backend name, version, unit convention, and relevant build policy |

Native enumeration order, transient entity numbers, and kernel shape hashes are not stable
semantic identifiers. If a kernel exposes operation history, validate it before declaring
`supports_topology_history=True`.

### Translate exceptions at the boundary

Use the package error taxonomy consistently:

- `UnsupportedCapabilityError`: valid request outside declared adapter support;
- `InvalidGeometryError`: portable inputs cannot describe the requested geometry; and
- `BackendEvaluationError`: the native kernel failed while evaluating supported input.

Preserve the native exception as the cause:

```python
try:
    native = kernel.make_box(length, width, height)
except KernelError as error:
    message = f"my-cad-kernel failed while evaluating {definition.id!r}"
    raise BackendEvaluationError(message) from error
```

Do not wrap `UnsupportedCapabilityError` as a generic kernel failure.

## Meshing backend contract

A meshing adapter implements `common_geometry.meshing.Mesher` and returns a `MeshArtifact`:

```python
from pathlib import Path

from common_geometry.meshing import MeshArtifact, MeshSpecification
from common_geometry.model import AssemblyDefinition, Definition


class MyMesher:
    name = "my-mesher"

    def __init__(self, output_path: Path) -> None:
        self._output_path = output_path

    def mesh(
        self,
        model: Definition | AssemblyDefinition,
        specification: MeshSpecification,
    ) -> MeshArtifact:
        # Translate geometry, controls, regions, and interfaces here.
        return MeshArtifact(path=self._output_path, semantic_entities={})
```

The Gmsh module is currently a reserved entry point, not a complete adapter to copy.

### Choose the geometry route explicitly

A mesher may:

1. consume an evaluated CAD result from a compatible CAD backend;
2. import a temporary CAD exchange file with a documented sidecar mapping; or
3. translate portable recipes directly into the meshing engine.

Whichever route is chosen, document which operations, assemblies, and semantic mappings
survive. Never assume CAD face order or imported entity numbers are stable.

Temporary files must be bounded to a caller-controlled or safely created temporary directory
and cleaned up unless they are the requested artifact.

### Honour mesh specifications exactly

`MeshSpecification` currently carries:

- an optional unit-bearing `global_size`;
- requested `region_ids`;
- requested `interface_ids`; and
- a `conformal` requirement.

Convert `global_size` at the mesher boundary. If the engine cannot produce a conformal mesh
when `conformal=True`, raise `UnsupportedCapabilityError` rather than returning a
non-conformal result.

Every requested region and interface must resolve unambiguously. Missing, duplicated, or
empty selections are errors unless a future specification explicitly permits them.

### Preserve semantic entity mappings

`MeshArtifact.semantic_entities` maps stable semantic IDs or complete occurrence paths to
native mesh entity IDs:

```python
MeshArtifact(
    path=output_path,
    semantic_entities={
        "plant/skid-a/pump-1": (12,),
        "boundary:inlet": (41, 42),
    },
)
```

For Gmsh this would normally correspond to deliberately created physical groups, not raw
entity enumeration. Validate the written file by reopening it and checking that required
groups and element blocks exist.

## Optional dependency packaging

Keep large or platform-specific alternative engines behind extras:

```toml
[project.optional-dependencies]
my-cad = ["my-cad-kernel>=2,<3"]
my-mesher = ["my-meshing-engine>=5,<6"]
```

Put adapter code in an explicit module, for example:

```text
src/common_geometry/backends/my_cad.py
src/common_geometry/meshing/my_mesher.py
```

An optional adapter module may import its dependency at module scope because callers opted
into that module. Do not eagerly import it from `common_geometry.backends` or
`common_geometry.meshing` unless the dependency is required by the core installation.
Provide a clear installation error when the optional package is absent.

The repository does not currently discover third-party entry points. An externally packaged
adapter should expose its class from its own package and document direct construction.

## Testing an adapter

Backend tests should cover contracts as well as successful geometry.

### CAD tests

- Protocol conformance under strict mypy and ty.
- Every declared operation has a real implementation.
- Undeclared operations raise `UnsupportedCapabilityError`.
- Mixed authored units produce identical native dimensions.
- Kernel errors retain their original exception as `__cause__`.
- Reused definitions do not share mutable placement state.
- Reused nested assemblies produce distinct path keys and correct world placements.
- Boolean volumes, bounding boxes, and section areas match analytic invariants.
- Topology history claims are validated against splits, merges, and deletions.

### Meshing tests

- Unit-bearing mesh sizes reach the engine in the documented native unit.
- Conformity requirements are honoured or rejected explicitly.
- Every requested region and interface has a non-empty mapping.
- The artifact exists and can be reopened by an independent reader.
- Required element types and physical groups survive serialization.
- Temporary resources are cleaned up on success and failure.
- Repeated assembly occurrences remain distinguishable by complete path.

Mark tests requiring native CAD with `pytest.mark.cad` and meshing-engine tests with
`pytest.mark.mesh`. Keep backend-free contract tests in `tests/unit`.

Run the complete project gates before submitting an adapter:

```bash
uv run ruff format --check .
uv run ruff check .
uv run mypy src
uv run ty check --error-on-warning
uv run pytest
uv run --extra docs mkdocs build --strict
uv build
```

## Review checklist

- [ ] Native objects never enter portable definitions or metadata.
- [ ] Capabilities exactly match implemented operations and dimensions.
- [ ] Units are converted once at a documented boundary.
- [ ] Unsupported requests never silently approximate.
- [ ] Assembly occurrence paths remain unique under nested reuse.
- [ ] Native errors are wrapped without losing their cause.
- [ ] Correspondence mappings use stable semantic IDs or occurrence paths.
- [ ] Optional dependencies do not break a core installation.
- [ ] Real-kernel tests validate geometry or mesh invariants.
- [ ] User and API documentation name the backend's limitations.
