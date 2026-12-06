# Geometry package TODO

This package owns geometry recipes, CAD evaluation, geometric validation, semantic
identity, and geometry export. External tools own partitioning for mesh generation,
mesh sizing, physical mesh groups, element generation, mesh-quality checks, and mesh
export. The handoff should provide geometry, units, placements, and semantic metadata
without requiring this package to run a mesher.

## Priority 1 — Correctness before new geometry features

- [ ] Isolate `Build123dBackend.evaluate()` from ambient build123d builders, locations,
  and workplanes. Use private operation modes where appropriate and verify that identical
  recipes produce identical geometry inside and outside caller contexts, without modifying
  the caller's builder.
- [ ] Separate definition-shape correspondence from occurrence-shape correspondence in
  `backends/build123d.py`. Use structured occurrence-path keys and reject conflicting
  definitions with the same identity. Add a regression for a definition ID such as
  `root/a` colliding with an occurrence path and corrupting reported volume.
- [ ] Reject non-finite dimensions, coordinates, angles, scale factors, and direction
  components before entering native code. Validate scalar shape and dimensionality too.
- [ ] Add operation-specific validation of evaluated geometry before reporting success.
  Check kernel validity, expected geometric dimension, and degenerate output. Define when
  empty results and multiple disconnected components are acceptable rather than applying
  a solid-only rule to every result.
- [ ] Validate sheet boundaries and holes for closure, coplanarity, self-intersection,
  containment, and mutual intersection. Reject a hole larger than its outer boundary even
  when the kernel constructs a valid face. Define touching and nested-hole behavior.

## Priority 2 — Stable geometry and semantic contracts

- [ ] Define the geometry handoff contract for external tools: coordinate units, root shape,
  placed occurrences, dimensional entity references, semantic labels, and provenance.
  Document which semantics each supported export format can preserve.
- [ ] Distinguish construction-source correspondence from entities that survive in final
  output. Implement semantic selection resolution with explicit cardinality checks and
  errors for missing or ambiguous selections; avoid persistent labels based on face order.
- [ ] Define propagation rules for labels and material references through transforms,
  Booleans, extrusion, and sectioning. Represent generated, modified, and deleted topology
  where backend history supports it; fail explicitly when a requested association cannot
  be preserved reliably.
- [ ] Introduce a unit-bearing geometry tolerance policy for coincidence, sewing, healing,
  and minimum features. Document absolute versus scale-relative behavior and make repairs
  explicit and diagnosable.
- [ ] Apply invariants at public record construction boundaries, including direct
  `AssemblyDefinition(...)` construction, so sibling tag and occurrence-ID checks cannot
  be bypassed by skipping facade helpers.
- [ ] Make parameters and metadata recursively detached and immutable. Prevent mutations
  of caller-owned nested lists, dictionaries, or quantities from changing existing recipes.
- [ ] Add failing definition ID, operation, and occurrence path to backend exceptions while
  preserving the original exception as the cause.

## Priority 3 — Export, reproducibility, and execution

- [ ] Implement a versioned recipe/quantity codec, including custom-unit handling and an
  explicit policy for unsupported schema versions. Provide recipe transport suitable for
  process workers; current mapping proxies cannot be pickled directly.
- [ ] Implement CAD export with a semantic manifest sidecar. Choose an initial format based
  on an external consumer's requirements and verify units, placements, geometry, and entity
  associations by importing the exported artifact again. Do not promise portable entity
  identity across export/import until it is demonstrated.
- [ ] Record backend and kernel versions, native units, tolerance settings, and applied
  repairs in evaluation/export provenance.
- [ ] Document native-object ownership and mutation rules. Test retaining extracted faces
  and edges after releasing parent results. Measure intermediate-shape retention on large
  recipe graphs and make history retention optional if necessary.
- [ ] Document supported concurrency behavior and verify independent sequential and
  process-based builds. Establish evidence before promising threaded kernel execution.
- [ ] Cache reusable definition evaluation within a build after identity validation and
  native-shape mutation rules are established.
- [ ] Decide whether recipe-only installations should avoid CAD dependencies. If so, move
  build123d to an optional extra and avoid importing it when only backend protocols are
  requested.

## Scope cleanup

- [ ] Update `docs/architecture/roadmap.md` and other architecture documentation to place
  meshing outside this package. Replace planned Gmsh partitioning and physical-group
  generation with geometry export and an external-tool handoff.
- [ ] Remove or relocate the reserved `meshing/gmsh.py` adapter, `Mesher`,
  `MeshSpecification`, and `MeshArtifact` declarations. Remove the `mesh` dependency extra
  and mesh-only test configuration if no in-package consumer remains.
- [ ] Keep mesher-specific settings and algorithms out of the geometry API. External
  integrations may translate exported semantic labels into their own physical groups,
  boundary conditions, and material assignments.

## Verification and CI

- [ ] Add regressions for ambient contexts, correspondence collisions, non-finite inputs,
  self-intersecting polygons, and invalid sheet holes.
- [ ] Add geometric invariants for near-coincident faces, slivers, high aspect ratios,
  tiny and large coordinate scales, empty/disjoint Booleans, and nested placements.
  Check validity, volume/area, bounds, component counts, and closure as applicable.
- [ ] Add geometry-export round-trip tests and one documented handoff example consumed by
  an external tool. Keep mesh-quality and solver-convention validation in that tool's
  integration suite.
- [ ] Test installation and execution from built wheel and source-distribution artifacts
  in clean environments. Add Windows CI if Windows is an intended supported platform;
  retain Linux and macOS native-backend coverage.

## Later geometry features

- [ ] Add fillet, chamfer, shell, and offset after validation and semantic topology contracts
  are established.
- [ ] Add sweep and loft with explicit profile compatibility checks.
- [ ] Extend occurrence transforms beyond translation with documented composition order
  and tests for nested rotations and placements.
