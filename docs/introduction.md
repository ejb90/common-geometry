# Introduction

`common-geometry` is a scriptable geometry layer built on and extending build123d. It aims
to make geometry definitions portable, unit-aware, semantically meaningful, and reproducible
without reimplementing the CAD engine underneath them.

## Why another layer?

build123d already provides a strong Python API for constructing exact boundary-representation
geometry through OpenCASCADE. It supplies primitives, sketches, Boolean operations,
extrusions, revolutions, sweeps, lofts, transforms, topology queries, and export. Those are
the geometric capabilities this project intends to use rather than reproduce.

Engineering and simulation workflows also need information that is not naturally represented
by a transient native CAD shape:

- authored physical units and dimensional validation;
- stable definition IDs and independently identified occurrences;
- reusable bodies and nested assembly references;
- structured metadata, materials, named regions, and named boundaries;
- a serializable construction recipe rather than only an evaluated shape;
- semantic topology correspondence through operations;
- reproducibility manifests and backend provenance; and
- mappings from geometry semantics into mesh regions and boundary groups.

`common-geometry` adds those concerns around build123d.

## How the layers fit together

```text
Python authoring code
        │
        ▼
common-geometry
  typed constructors, units, recipe graph, metadata,
  definitions, occurrences, selections and persistence
        │
        ▼
build123d adapter
  parameter conversion, CAD operations, topology history
  and semantic-to-native correspondence
        │
        ▼
build123d + OpenCASCADE
  exact curves, faces, solids, Boolean operations and export
```

The portable model is authoritative for intent. Evaluated build123d/OpenCASCADE objects are
backend results: they may be cached, viewed, exported, or passed to meshing, but native object
identity and topology enumeration are not treated as persistent semantic identifiers.

## Responsibility split

| build123d provides | common-geometry adds |
| --- | --- |
| Exact CAD primitives and operations | Portable, versioned construction recipes |
| OpenCASCADE BRep evaluation | Pint quantities and dimensional validation |
| Native topology and geometric queries | Stable definition and occurrence identity |
| Labels, colours, and native placement | Structured metadata and semantic selections |
| CAD import and export | Reproducibility manifests and recipe sidecars |
| Python-driven model construction | Reusable definitions and nested assembly references |
| Shape history available from supported operations | Validated topology-lineage mappings |
| Geometry usable by downstream mesh tools | Named region, boundary, and interface mappings |

## What it is not

`common-geometry` is not another solid modeller, a replacement for OpenCASCADE, or a promise
of universal backend equivalence. It does not infer arbitrary regions from line networks or
silently approximate unsupported operations. Backend capability gaps and ambiguous topology
mappings must remain visible.

## Current status

!!! info "Current implementation"

    The repository implements backend-neutral records, units, validation, metadata,
    occurrences, assemblies, and a concrete build123d evaluator. The evaluator covers common
    profiles and solids, rigid transforms, uniform scaling, Booleans, extrusion, revolution,
    sectioning, and compound assemblies. Selection-driven modifications such as fillet and
    chamfer await a portable topology-selector model.

Continue with [installation](guides/installation.md), then explore the executable
[examples](examples/index.md) and generated [API reference](reference/index.md).
