# common-geometry documentation

`common-geometry` is a unit-aware, reproducible geometry layer built on build123d and
OpenCASCADE. It preserves a portable construction recipe and semantic model around exact CAD
evaluation.

The implementation brief is the normative source for intended behaviour. The current
package provides the portable Stage 1 model plus an executable build123d vertical slice for
common profiles, primitives, transformations, Booleans, extrusion, revolution, and sections.

## Start here

- [Introduction](introduction.md) explains the project and its relationship to build123d.
- [Units and parameters](guides/units.md) explains how bare values and quantities interact.
- [Definitions and instances](guides/definitions-and-instances.md) explains reusable recipes.
- [Examples](examples/index.md) contains complete authoring scripts.
- [API reference](reference/index.md) is generated from the package docstrings.
- [Architecture](architecture/overview.md) records dependency direction and invariants.

!!! note "Current scope"

    The package evaluates its declared build123d operations. Sweep, loft, topology-selection
    modifications, persistence, and meshing remain staged work. Unsupported operations fail
    explicitly rather than falling back to an approximation.
