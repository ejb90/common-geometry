# Materials and metadata

`common-geometry` separates physical properties from portable semantic annotations.

Explore the runnable [material recipes](../examples/material-recipes.md) for tabbed variants
of physical data, library references, mixture bases, and compression conventions.

## Physical material records

Use `MaterialDefinition` for identity, bulk state, provenance, and optional domain data.
Only `id` is required. Unknown or unspecified values remain `None`; no material is assumed
to be elastic, conductive, or even solid.

| Fields | Purpose |
| --- | --- |
| `id`, `name`, `description` | Stable identity and human-readable description |
| `density`, `state` | Nominal density for mass reports and physical phase |
| `initial_state`, `reference_state` | Independent thermodynamic conditions |
| `composition` | Explicit mixture of isotopes, elements, and compounds |
| `mechanical`, `thermal` | Optional typed property groups |
| `modelling` | External material names, codes, models, and libraries |
| `properties` | Additional unit-bearing properties, each nullable |
| `source_uri`, `source_version` | Provenance of the physical data |

All physical values, including dimensionless Poisson ratio, use scalar Pint quantities.
Supplied named values validate dimensions and ranges. Every physical property can be `None`
(Python), exported as `null` (JSON), including entries in `properties`. A null value means
unspecified: it may be supplied by a reference library or consuming adapter. Null is never
interpreted as zero, and the core does not fetch or interpolate library data.

```python
from common_geometry import Sphere, units as u
from common_geometry.materials import MaterialDefinition, MaterialState, MechanicalProperties

steel = MaterialDefinition(
    id="material:steel-s355",
    name="S355 steel",
    density=7850 * u.kg / u.m**3,
    reference_state=MaterialState(temperature=293.15 * u.K, pressure=101325 * u.Pa),
    state="solid",
    mechanical=MechanicalProperties(
        elastic_modulus=210 * u.GPa,
        poisson_ratio=0.3 * u.dimensionless,
    ),
    source_uri="urn:example:material-datasheet:S355",
    source_version="rev-4",
)

body = Sphere(
    radius=10 * u.mm,
    id="body",
    metadata={"material_id": steel.id},
)
```

The optional mechanical group describes scalar isotropic data (moduli, strengths, and Poisson
ratio). Thermal data includes conductivity, specific heat, expansion coefficient, and melting
temperature. Use `properties` for quantities such as electrical conductivity, viscosity, or
other domain-specific data. Tensor and temperature-dependent laws belong in an external
model referenced by `modelling`.

Existing `properties={"density": ...}` records still work. `resolved_density` returns the
named density when provided, otherwise the legacy entry. Supplying both with non-null values requires equivalence. A null legacy density entry
does not conflict with a supplied nominal density. Reports include the resolved density in `properties` as well as the named field when
specified. Other legacy property keys remain extension data; they are not automatically
promoted into the typed groups.

The material source describes where the property values came from, separately from the
geometry source such as a drawing or imported CAD model.

## Initial and reference states

`MaterialState` holds independently nullable `density`, `temperature`, `pressure`,
`specific_internal_energy`, `compression`, and `compression_convention` fields. Use
`initial_state` for starting thermodynamic conditions and `reference_state` for the reference
conditions used by property data or an equation of state (EOS). Neither state is inferred
from the other, and values do not have to match.

```python
from common_geometry.materials import MaterialDefinition, MaterialState

material = MaterialDefinition(
    id="material:eos-example",
    density=8000 * u.kg / u.m**3,
    initial_state=MaterialState(
        density=8800 * u.kg / u.m**3,
        temperature=400 * u.K,
        pressure=2 * u.GPa,
        specific_internal_energy=10 * u.kJ / u.kg,
        compression=0.1 * u.dimensionless,
        compression_convention="rho/rho_ref - 1",
    ),
    reference_state=MaterialState(
        density=8000 * u.kg / u.m**3,
        temperature=300 * u.K,
        pressure=0 * u.Pa,
        specific_internal_energy=0 * u.J / u.kg,
        compression=0 * u.dimensionless,
        compression_convention="rho/rho_ref - 1",
    ),
)
```

These values illustrate the schema, rather than a calibrated EOS. There is no EOS evaluation
or consistency calculation between the supplied conditions.

| State field | Dimensions and meaning |
| --- | --- |
| `density` | Mass/volume, non-negative |
| `temperature` | Absolute temperature, non-negative after conversion to kelvin |
| `pressure` | Absolute pressure, non-negative; convert gauge values before supplying them |
| `specific_internal_energy` | Energy/mass, e.g. J/kg; signed because the energy zero depends on the model |
| `compression` | Finite dimensionless quantity; its sign and zero depend on the declared convention |
| `compression_convention` | Explicit non-empty definition, required whenever compression has a value |

For example, `rho/rho_ref` has reference value one, while `rho/rho_ref - 1` has reference
value zero. Conventions are descriptive strings, preserved without interpretation. Use an
explicit formula or a precise solver convention identifier. The package does not convert
between conventions, infer compression from densities, or check an EOS relationship.
A convention may be declared with `compression=None` for later library resolution.

Top-level `MaterialDefinition.density` is the nominal density used for geometry mass reports.
`initial_state.density` and `reference_state.density` describe different roles and do not
supply report density automatically. Set the nominal density explicitly for the state you
want a report to represent, or let a consuming adapter resolve it before reporting. If only
state densities or a library reference are present, report density and mass remain unknown.
The `state` field on `MaterialDefinition` denotes physical phase (`solid`, `liquid`, `gas`,
or `plasma`), independently of the initial/reference records.

## Isotopes, elements, and compounds

A `Composition` declares one fraction basis: `mass`, `atom`, `mole`, or `volume`. Components
can mix kinds and can contain nested compositions with their own bases. For example, an
enriched element can specify its isotopic composition independently of the bulk mixture.
The following fractions are illustrative, not a certified material recipe:

```python
from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

boron_isotopics = Composition(
    basis="atom",
    components=(
        CompositionComponent(name="B-10", kind="isotope", fraction=0.8),
        CompositionComponent(name="B-11", kind="isotope", fraction=0.2),
    ),
)
mixture = MaterialDefinition(
    id="material:example-mixture",
    composition=Composition(
        basis="mass",
        components=(
            CompositionComponent(
                name="B",
                kind="element",
                fraction=0.1,
                composition=boron_isotopics,
            ),
            CompositionComponent(name="C-12", kind="isotope", fraction=0.2),
            CompositionComponent(name="H2O", kind="compound", fraction=0.7),
        ),
    ),
)
```

A directly constructed `Composition` must be non-empty, contain unique `(kind, name)`
entries, and have finite fractions in `(0, 1]` summing to one within an absolute tolerance of
`1e-8`. Use `Composition.from_amounts` when you have measured masses, volumes, mole amounts,
atom counts, percentages, or other relative proportions instead of fractions.

### Normalise measured ingredient amounts

```python
from common_geometry import units as u
from common_geometry.materials import Composition, CompositionAmount

weighed = Composition.from_amounts(
    basis="mass",
    components=(
        CompositionAmount("Fe", "element", 25 * u.g),
        CompositionAmount("Cr", "element", 0.075 * u.kg),
    ),
)
# Mass fractions: Fe = 0.25, Cr = 0.75.
```

Compatible quantities are converted before dividing by the total. Bare numbers also work:
`amount=80` and `amount=20` give fractions 0.8 and 0.2 on the selected basis. A recipe must
use quantities throughout or bare relative amounts throughout; a number alongside `1 * u.kg`
does not acquire an assumed unit. All inputs must be finite and non-negative. Zero-amount
ingredients are omitted; empty recipes and zero totals are rejected. Repeated nonzero
`(kind, name)` entries are rejected rather than merged ambiguously. Input amounts and nested
compositions are not modified. The returned composition retains normalised fractions, rather
than the original measured amounts or total recipe mass.

| Recipe basis | Quantity inputs |
| --- | --- |
| `mass` | Compatible masses such as g and kg |
| `volume` | Compatible volumes such as ml and litre |
| `mole` | Amounts of substance such as mol and mmol; compounds count formula units |
| `atom` | Dimensionless counts or percentages; elements and isotopes only |

Normalisation occurs independently for each nested recipe. All relative input values must
share the declared basis. Converting mass fractions to atom fractions requires chemical
masses and is performed by the expansion helpers below, rather than by amount normalisation.

### Expand to full elemental or isotopic fractions

```python
from common_geometry.materials import expand_elementals, expand_isotopics

# Resolve either a directly authored composition or one normalized from measured amounts.
elementals = expand_elementals(weighed, basis="mass")
isotopics = expand_isotopics(weighed, basis="atom")

for component in isotopics.components:
    print(component.name, component.fraction)
```

Both helpers accept mixtures of elements, explicit isotopes, compounds, and nested
compositions on any supported input basis. They return new, flat `Composition` records
containing only elements or only isotopes, with repeated species aggregated and fractions
normalised to one. Output bases are `atom` (default) and `mass`. Compound formula counts,
atomic masses, and natural isotope abundances come from
[`periodictable`](https://periodictable.readthedocs.io/en/latest/), a core dependency with
bundled data; no online lookup or external solver library is used. Expansion provenance
records `chemistry_provider`, `chemistry_version`, and `expansion` on the returned composition,
and is retained in material exports. The lockfile pins the installed data-provider version.

- Elements without supplied isotopics use natural isotope abundances. Explicit isotope
  identities and nested enrichment take precedence for that constituent; other constituents
  containing the same element still use their own declared or natural distribution.
- Isotope inputs accept `B-10`, `10-B`, `B[10]`, and aliases such as `D` and `T`. Expanded
  names use `symbol-mass`, such as `B-10` or `H-2`. Element inputs use case-sensitive symbols.
- Compound names without nested chemistry must be parseable formulas, such as `H2O`,
  `Ca(OH)2`, or `H[2]2O`.
  Formula-level isotope labels are preserved. Expansion counts nuclei using neutral atomic
  masses; ion charge and electron mass changes are not modelled.
- A nested element composition must contain only that element. A nested compound
  composition must match its formula's elemental stoichiometry and any explicit isotope
  constraints. Formula-unit size is retained when that compound participates in a mole recipe.
  A project-specific compound label can be expanded from a complete nested composition in
  mass- or volume-basis parent recipes. A mole-basis parent needs a parseable formula to
  define how many atoms constitute one formula unit.
- Volume-basis constituents require positive, unit-bearing `density` values on each
  `CompositionComponent` or `CompositionAmount`. Those densities convert volume proportions
  to mass proportions before chemical expansion. No default elemental or bulk density is
  substituted. For example:

  ```python
  volumes = Composition.from_amounts(
      basis="volume",
      components=(
          CompositionAmount("H2O", "compound", 50 * u.ml, density=1 * u.g / u.cm**3),
          CompositionAmount("C2H6O", "compound", 50 * u.ml, density=0.8 * u.g / u.cm**3),
      ),
  )
  isotopics_by_mass = expand_isotopics(volumes, basis="mass")
  ```

These densities are illustrative. They do not determine mixture volume additivity or bulk
material density. Set top-level material density independently when reporting geometry mass.

If natural isotope abundances or required atomic masses are unavailable, isotopic expansion
raises `InvalidGeometryError`; supply explicit isotopics for elements without a natural
abundance distribution. Elemental expansion may still use the tabulated elemental mass.
Unknown or opaque library identifiers can remain in authored declarations, but must be
resolved to chemical identities before expansion. Neither helper silently returns a partial
composition. Constructing or exporting a material does not trigger chemistry expansion.
Generate elemental and isotopic views from the original recipe: the flat elemental view
discards enrichment details, so isotopically expanding that view assumes natural abundances
again.
See the [tabbed recipes](../examples/material-recipes.md) for measured amounts, natural
abundances, mixed recipes, enriched compounds, and volume-basis expansion.

## Declarative modelling libraries and null values

```python
from common_geometry.materials import MaterialDefinition, MaterialState, ModellingReference

solver_material = ModellingReference(
    code="project-solver",
    name="S355_elastic",
    library="project-materials",
    library_version="rev-4",
    library_uri="urn:example:solver-material-library",
    model="linear-elastic-isotropic",
    options={"region": "pressure-shell"},
)
library_backed = MaterialDefinition(
    id="material:library-steel",
    density=None,
    composition=None,
    mechanical=None,
    thermal=None,
    initial_state=MaterialState(temperature=300 * u.K, pressure=None),
    reference_state=None,
    properties={"electrical_conductivity": None},
    modelling=(solver_material,),
)
```

Several modelling references can describe the same material for different codes or libraries.
The physical material name, solver material name, constitutive model, and library are
independent. A reference requires `code`, `name`, and `library` to identify the external
record; its model, library version, and URI may be null. Options are string-to-string
settings. References are declarative: no code is imported, no library is fetched, and no
missing value is resolved automatically. Library selection, compatibility, and any precedence
between authored values and library values are the consuming adapter's responsibility.

An entire optional group can be null, or individual values inside a group can be null:
`mechanical=None` and `mechanical=MechanicalProperties(elastic_modulus=None)` both leave
elastic modulus unspecified, while preserving the authored structure in exports. Likewise,
`initial_state=None` differs structurally from `initial_state=MaterialState(temperature=None)`;
neither implies an initial temperature. Composition may be null when supplied externally;
an authored composition must still provide complete fractions with an explicit basis.

Material records snapshot their property and option mappings. `material.to_dict()` exports
all nested records, encoding supplied quantities as `{"value": ..., "unit": ...}` and
retaining nulls. Geometry reports preserve these declarations; unknown mass remains unknown
until nominal density is provided.

Surface finish is outside the material definition. Record part- or face-specific manufacturing
annotations in geometry metadata, using JSON-compatible values and explicit units where
needed. There is no `SurfaceFinish` record or finish field in the material API.

## Portable metadata

Definition, operation, assembly, and occurrence metadata must be JSON-compatible. Nested
dictionaries and lists are supported:

```python
metadata = {
    "source": {
        "uri": "urn:example:drawing:VESSEL-201",
        "revision": "B",
        "feature": "pressure shell",
    },
    "material_id": "material:steel-s355",
    "solver:region": "pressure-vessel",
    "requirements": ["REQ-10", "REQ-12"],
}
```

Use namespaced keys such as `solver:boundary`, `mesh:target_size_mm`, and
`manufacturing:serial` for extension data. Reserve simple core keys such as `material_id` and
`source` for shared conventions.

## Put metadata at the right level

| Level | Suitable information |
| --- | --- |
| Definition | Material assignment, design source, semantic role |
| Operation | Manufacturing feature ID, operation source, result classification |
| Boundary curve | Boundary condition, named edge, mesh intent |
| Occurrence | Serial number, batch, inspection state, placement-specific override |
| Assembly | Project, analysis case, bill-of-material context |

Metadata is not silently inherited through geometry operations. Assign result-level metadata
explicitly when an extrusion, Boolean, or other operation should carry a material or source
reference. This avoids silently selecting a material when combining incompatible bodies.

See the complete [material assignment](../examples/material-assignment.md),
[source provenance](../examples/source-provenance.md), and
[semantic metadata](../examples/semantic-metadata.md) examples.

## Report built objects

After CAD evaluation, create an inventory from the measured leaf occurrences:

```python
from common_geometry.backends import Build123dBackend
from common_geometry.reporting import build_manifest

result = Build123dBackend().evaluate(body)
manifest = build_manifest(result, materials=[steel])
manifest.write_csv("objects.csv")
manifest.write_json("objects.json")
```

Set `metadata={"name": "Pump casing", "material_id": steel.id}` on a part for a readable
object name. Occurrences can override both keys. Names otherwise fall back to local location
tags. Physical properties are resolved from the supplied material catalogue; missing density
leaves mass unknown. The [complete manifest example](../examples/object-manifest.md) includes
actual CSV and JSON output, hierarchy columns, and optional pandas DataFrame export.
JSON retains the full material definition. CSV and DataFrame rows retain the existing
`material_properties` mapping and add `material_definition` for composition, property groups,
initial/reference states, modelling references, and provenance; nested CSV cells are JSON encoded.
