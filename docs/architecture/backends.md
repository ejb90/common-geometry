# Backend boundary

Backend-native handles belong only in `EvaluatedResult`. Recipes remain serializable and do
not use native object identity or native shape hashes as persistent identifiers.

Every adapter declares supported operations and dimensions through `BackendCapabilities`.
Unsupported features must raise `UnsupportedCapabilityError`; kernel failures use
`BackendEvaluationError`. Approximation is never an implicit fallback.

The required first adapter converts normalized lengths to millimetres for build123d and
OpenCASCADE. Requiring the engine does not permit native handles to leak into the portable
IR. Gmsh remains an optional mesh-preparation path with explicit partitioning, physical
groups, and semantic mappings.

Implementation guidance and conformance expectations are documented in
[adding CAD and meshing backends](../contributing/backends.md).
