# Examples

Examples live under `examples/` as standalone Python programs or importable packages.
Geometry evaluation requires only the core installation; the VS Code viewer example needs
the optional `vscode` extra.

## Start with a complete model

- [Evaluated build123d bracket](build123d-bracket.md) combines primitives, placements, holes,
  Boolean subtraction, evaluation, and topology correspondence.
- [Visualise in VS Code](visualize-vscode.md) sends an evaluated result to the optional OCP
  CAD Viewer integration.
- [Panel recipe](panel.md) constructs an explicit line-based sheet and reusable occurrences.

## Explore geometry operations

- [Primitive catalogue](primitive-catalogue.md) evaluates the main profiles and solids.
- [Extruded profiles](extruded-profiles.md) compares several profile types.
- [Revolved profile](revolved-profile.md) checks a solid against an analytic volume.
- [Sheet with a hole](annular-sheet.md) builds and extrudes an annular profile.
- [Boolean operations](boolean-operations.md) compares union, difference, and intersection.
- [Transformations](transformations.md) composes all supported transformation recipes.
- [Planar sectioning](sectioning.md) extracts and measures a cross-section.
- [Complex polygonal part](complex-polygon-part.md) combines an irregular polygon, extrusion,
  fusion, drilled holes, rotation, material assignment, and hierarchical placement.

## Explore recipes and validation

- [Evaluated assemblies](evaluated-assemblies.md) demonstrates nested reusable occurrences.
- [Objects across files](objects-across-files.md) organises parts into a package, imports
  them into a subassembly, and reuses that subassembly in another file.
- [Evaluated mixed units](evaluated-mixed-units.md) shows authored and native units together.
- [Validation and capability errors](validation-errors.md) shows the package's failure modes.

## Add materials, provenance, and semantics

- [Material recipes](material-recipes.md) provides runnable tabs for reference and initial states,
  mechanical and thermal data, modelling libraries, elementals, compounds, and isotopics.
  It also normalises weighed ingredients and expands complete elemental/isotopic views.
- [Material assignment](material-assignment.md) keeps unit-bearing properties separate from
  portable geometry metadata.
- [Built-object manifest](object-manifest.md) exports names, assembly paths, positions,
  material properties, measured volumes, densities, and masses to CSV, JSON, and pandas.
- [Material and location assembly](material-location-assembly.md) places a revolved sphere,
  a box, and an explicit off-axis sphere inside a material-aware housing with location tags.
- [Source provenance](source-provenance.md) records drawing, revision, requirements, and
  feature-level origins.
- [Semantic and occurrence metadata](semantic-metadata.md) adds solver boundaries, mesh
  intent, analysis regions, serial numbers, and inspection state at the appropriate levels.

Run any example from the repository root:

```bash
uv run python examples/primitive_catalogue.py
uv run python examples/boolean_operations.py
uv run python examples/evaluated_assemblies.py
```
