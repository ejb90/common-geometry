# Architecture overview

The core dependency direction is deliberately one-way:

```text
typed API -> model records -> parameter/metadata validation
                         |
                         +-> backend protocol -> required build123d adapter
                         +-> meshing protocol -> optional Gmsh adapter
                         +-> persistence codecs and migrations
```

Recipes contain portable values and references, never native CAD handles. Evaluation
produces an `EvaluatedResult` containing native objects, topology correspondence,
diagnostics, and backend provenance. Semantic selections and mesh controls remain separate
from the geometry graph so metadata-only edits do not force CAD recomputation.

## Implemented vertical path

1. Author unit-aware profiles and principal solid primitives as immutable recipes.
2. Compose translations, rotations, mirrors, scaling, Booleans, extrusion, and revolution.
3. Evaluate recipe graphs through build123d at a fixed millimetre native scale.
4. Return native results with source-ID correspondence and backend provenance.
5. Evaluate reusable occurrences and nested assemblies as compounds.

Topology selectors and history, persistence, export sidecars, and the Gmsh physical-group
path remain the next architectural layers.

## Invariants fixed by this skeleton

- Definition IDs, occurrence IDs, and eventual content hashes are distinct concepts.
- Instance tags are sibling-local; complete location paths are derived from root traversal.
- Unique direct assembly children normalize to identity instances; repetitions must be explicit.
- Explicit quantities retain authored units; bare non-zero lengths require a unit context.
- Assemblies group objects and do not imply fuse, partition, contact, or conformal meshing.
- Unsupported adapter capabilities must be reported explicitly.
- build123d is installed by default, but its native handles remain outside the portable IR.
- Optional meshing and viewing dependencies do not enter the portable model.
