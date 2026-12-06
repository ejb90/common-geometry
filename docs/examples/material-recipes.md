# Material recipes

Choose a material-data or composition type below. Each tab is a complete runnable example
with its own imports and command. Every script prints the full material as JSON, including
units and explicit nulls, and runs with the core installation. Values, mixtures, and solver
names are illustrative; use verified project data for actual analyses.

The [material assignment](material-assignment.md) example attaches a material to geometry.
The [materials guide](../guides/materials-and-metadata.md) explains field semantics and
validation rules.

## Material data by type

Use **Reference** for baseline thermodynamic conditions, **Initial** for starting conditions,
**Mechanical** or **Thermal** for physical property groups, and **Modelling** for declarative
external library references. **Extensions** demonstrates electrical properties outside the
typed groups. These types can be combined in one material, as shown in **Combined**.

=== "Minimal"

    Declare identity alone. Physical values and groups remain null until supplied.

    Run from the repository root:

    ```bash
    uv run python examples/materials/minimal.py
    ```

    ```python
    """Declare only a material identity, leaving physical values unspecified."""

    import json

    from common_geometry.materials import MaterialDefinition

    material = MaterialDefinition(id="material:unspecified", name="Unspecified material")

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Reference"

    Declare the baseline density, temperature, pressure, specific internal energy, and
    compression used by property data or an EOS. Initial conditions remain unspecified.
    Reference density alone does not supply nominal density for geometry mass reports.

    Run from the repository root:

    ```bash
    uv run python examples/materials/reference_state.py
    ```

    ```python
    """Declare baseline conditions used by material property data or an EOS."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState

    material = MaterialDefinition(
        id="material:reference-example",
        density=None,
        reference_state=MaterialState(
            density=8000 * u.kg / u.m**3,
            temperature=300 * u.K,
            pressure=0 * u.Pa,
            specific_internal_energy=0 * u.J / u.kg,
            compression=0 * u.dimensionless,
            compression_convention="rho/rho_ref - 1",
        ),
        initial_state=None,
    )

    # Reference density alone does not supply nominal density for mass reports.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Initial"

    Declare starting conditions independently of reference conditions. Here nominal density
    explicitly selects the initial density for geometry mass reports. Compression is null,
    so no compression convention is required.

    Run from the repository root:

    ```bash
    uv run python examples/materials/initial_state.py
    ```

    ```python
    """Declare starting conditions independently of reference conditions."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState

    material = MaterialDefinition(
        id="material:initial-example",
        # Choose this initial density explicitly for geometry mass reports.
        density=8800 * u.kg / u.m**3,
        initial_state=MaterialState(
            density=8800 * u.kg / u.m**3,
            temperature=400 * u.K,
            pressure=2 * u.GPa,
            specific_internal_energy=10 * u.kJ / u.kg,
            compression=None,
        ),
        reference_state=None,
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Mechanical"

    Supply isotropic elastic properties and yield strength. Unspecified moduli and strengths
    stay null; thermal data is optional. No elastic relationships are calculated automatically.

    Run from the repository root:

    ```bash
    uv run python examples/materials/mechanical.py
    ```

    ```python
    """Supply optional isotropic mechanical data without requiring thermal data."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MechanicalProperties

    material = MaterialDefinition(
        id="material:mechanical-example",
        mechanical=MechanicalProperties(
            elastic_modulus=200 * u.GPa,
            poisson_ratio=0.3 * u.dimensionless,
            shear_modulus=None,
            bulk_modulus=None,
            yield_strength=250 * u.MPa,
            ultimate_strength=None,
        ),
        thermal=None,
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Thermal"

    Supply thermal conductivity, specific heat, and expansion at a reference temperature.
    Melting temperature and mechanical data remain null. No temperature interpolation is performed.

    Run from the repository root:

    ```bash
    uv run python examples/materials/thermal.py
    ```

    ```python
    """Supply optional thermal data without assuming a mechanical constitutive law."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState, ThermalProperties

    material = MaterialDefinition(
        id="material:thermal-example",
        reference_state=MaterialState(temperature=300 * u.K),
        thermal=ThermalProperties(
            conductivity=40 * u.W / (u.m * u.K),
            specific_heat=500 * u.J / (u.kg * u.K),
            expansion_coefficient=12e-6 / u.K,
            melting_temperature=None,
        ),
        mechanical=None,
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Extensions"

    Use the extension mapping for specialized properties such as electrical conductivity.
    Each value is a scalar unit-bearing quantity or null. The consuming adapter interprets
    the authored property names and checks their domain-specific dimensions.

    Run from the repository root:

    ```bash
    uv run python examples/materials/extension_properties.py
    ```

    ```python
    """Declare specialized electrical properties through the extension mapping."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition

    material = MaterialDefinition(
        id="material:electrical-example",
        properties={
            "electrical_conductivity": 1e6 * u.S / u.m,
            "relative_permittivity": None,
        },
    )

    # Extension names are authored keys; their physical dimensions are not inferred.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Modelling"

    Identify mechanical and thermal material records in separate external libraries while
    leaving physical values null. References are declarative: no library is loaded and no
    null value is resolved automatically.

    Run from the repository root:

    ```bash
    uv run python examples/materials/library_backed.py
    ```

    ```python
    """Leave values null and declare material identities in two external libraries."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState, ModellingReference

    material = MaterialDefinition(
        id="material:library-backed",
        name="Library-backed solid",
        density=None,
        composition=None,
        mechanical=None,
        thermal=None,
        initial_state=MaterialState(temperature=300 * u.K, pressure=None),
        reference_state=None,
        properties={"electrical_conductivity": None},
        modelling=(
            ModellingReference(
                code="mechanical-solver",
                name="solid_elastic",
                library="project-mechanical-materials",
                library_version="rev-2",
                model="linear-elastic-isotropic",
            ),
            ModellingReference(
                code="thermal-solver",
                name="solid_thermal",
                library="project-thermal-materials",
                library_uri="urn:example:thermal-library",
                options={"interpolation": "linear"},
            ),
        ),
    )

    # This exports the references and nulls; it does not load either library.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Combined"

    Combine nominal density, reference conditions, mechanical and thermal groups, extension
    properties, and provenance in one material definition.

    Run from the repository root:

    ```bash
    uv run python examples/materials/physical_properties.py
    ```

    ```python
    """Supply nominal density, optional physical groups, and extension properties."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import (
        MaterialDefinition,
        MaterialState,
        MechanicalProperties,
        ThermalProperties,
    )

    material = MaterialDefinition(
        id="material:example-solid",
        name="Illustrative solid",
        state="solid",
        density=7800 * u.kg / u.m**3,
        reference_state=MaterialState(temperature=293.15 * u.K, pressure=101325 * u.Pa),
        mechanical=MechanicalProperties(
            elastic_modulus=200 * u.GPa,
            poisson_ratio=0.3 * u.dimensionless,
            yield_strength=250 * u.MPa,
        ),
        thermal=ThermalProperties(
            conductivity=40 * u.W / (u.m * u.K),
            specific_heat=500 * u.J / (u.kg * u.K),
            expansion_coefficient=12e-6 / u.K,
        ),
        properties={"electrical_conductivity": 1e6 * u.S / u.m},
        source_uri="urn:example:material-data:solid",
        source_version="rev-1",
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

## Normalise ingredient amounts

Enter the amounts you actually mixed using `Composition.from_amounts`. It converts compatible
units, normalises positive ingredient amounts to fractions, and omits zero-amount ingredients.
Use one basis per recipe and either quantities throughout or bare relative numbers throughout.
Negative amounts, incompatible units, mixed bare/quantity inputs, and zero totals are rejected.
The returned composition stores fractions; the original measured amounts remain in your recipe
source. Normalisation does not infer mixture density or expand chemical identities.

=== "Mass recipe"

    Enter 25 g Fe and 0.075 kg Cr. The units are converted before normalisation, giving
    mass fractions 0.25 Fe and 0.75 Cr.

    Run from the repository root:

    ```bash
    uv run python examples/materials/mass_recipe.py
    ```

    ```python
    """Normalize the measured masses of ingredients after mixing."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

    material = MaterialDefinition(
        id="material:weighed-mixture",
        composition=Composition.from_amounts(
            basis="mass",
            components=(
                CompositionAmount(name="Fe", kind="element", amount=25 * u.g),
                CompositionAmount(name="Cr", kind="element", amount=0.075 * u.kg),
            ),
        ),
    )

    # The 100 g recipe exports mass fractions 0.25 Fe and 0.75 Cr.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Relative amounts"

    Enter relative isotope amounts 80 and 20. The atom-basis recipe normalises these to
    0.8 and 0.2. Bare numbers are proportions, not quantities with an implied unit.

    Run from the repository root:

    ```bash
    uv run python examples/materials/relative_amounts.py
    ```

    ```python
    """Normalize relative isotope amounts or percentages into atom fractions."""

    import json

    from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

    material = MaterialDefinition(
        id="material:relative-isotope-amounts",
        composition=Composition.from_amounts(
            basis="atom",
            components=(
                CompositionAmount(name="B-10", kind="isotope", amount=80),
                CompositionAmount(name="B-11", kind="isotope", amount=20),
            ),
        ),
    )

    # The relative amounts export as atom fractions 0.8 and 0.2.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Mixed ingredients"

    Weigh an element, an isotope, and a compound together. The bulk mass recipe and nested
    boron atom recipe are normalised independently, retaining their respective bases.

    Run from the repository root:

    ```bash
    uv run python examples/materials/mixed_mass_recipe.py
    ```

    ```python
    """Normalize weighed elements, isotopes, and compounds with nested isotopics."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

    boron_isotopics = Composition.from_amounts(
        basis="atom",
        components=(
            CompositionAmount(name="B-10", kind="isotope", amount=80),
            CompositionAmount(name="B-11", kind="isotope", amount=20),
        ),
    )
    material = MaterialDefinition(
        id="material:weighed-mixed-composition",
        composition=Composition.from_amounts(
            basis="mass",
            components=(
                CompositionAmount(
                    name="B", kind="element", amount=10 * u.g, composition=boron_isotopics
                ),
                CompositionAmount(name="C-12", kind="isotope", amount=20 * u.g),
                CompositionAmount(name="H2O", kind="compound", amount=0.07 * u.kg),
            ),
        ),
    )

    # Bulk mass fractions are 0.1, 0.2, and 0.7; nested atom fractions remain 0.8 and 0.2.
    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

## Composition by type

Use **Elementals**, **Compounds**, or **Isotopics** for a single constituent type and
**Mixed** to combine them with nested enrichment. **Volume mixture** demonstrates an
alternative fraction basis. Every composition declares a basis; finite positive fractions
must sum to one independently at each level. Direct construction preserves chemical
identifiers; use the expansion helpers below to resolve formulas and natural isotopics.
Mixture density is not inferred.

=== "Elementals"

    An illustrative elemental alloy uses 80% Fe and 20% Cr by mass. Element names do not
    implicitly specify isotope abundances.

    Run from the repository root:

    ```bash
    uv run python examples/materials/elemental_alloy.py
    ```

    ```python
    """Describe an illustrative elemental blend using mass fractions."""

    import json

    from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

    material = MaterialDefinition(
        id="material:fe-cr-example",
        name="Illustrative Fe-Cr blend",
        composition=Composition(
            basis="mass",
            components=(
                CompositionComponent(name="Fe", kind="element", fraction=0.8),
                CompositionComponent(name="Cr", kind="element", fraction=0.2),
            ),
        ),
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Compounds"

    Mole fractions count the authored compound formula units. Formulas are preserved as
    identifiers until passed to an elemental or isotopic expansion helper.

    Run from the repository root:

    ```bash
    uv run python examples/materials/compound_mixture.py
    ```

    ```python
    """Describe compounds using mole fractions of authored formula units."""

    import json

    from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

    material = MaterialDefinition(
        id="material:compound-mole-example",
        composition=Composition(
            basis="mole",
            components=(
                CompositionComponent(name="H2O", kind="compound", fraction=0.75),
                CompositionComponent(name="C2H6O", kind="compound", fraction=0.25),
            ),
        ),
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Isotopics"

    Specify isotope-only atom fractions directly. The B-10 fraction is 80% of the atoms,
    rather than 80% by mass. No natural abundance data is assumed.

    Run from the repository root:

    ```bash
    uv run python examples/materials/isotopics.py
    ```

    ```python
    """Describe an isotope-only composition using explicit atom fractions."""

    import json

    from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

    material = MaterialDefinition(
        id="material:boron-isotopics-example",
        composition=Composition(
            basis="atom",
            components=(
                CompositionComponent(name="B-10", kind="isotope", fraction=0.8),
                CompositionComponent(name="B-11", kind="isotope", fraction=0.2),
            ),
        ),
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Mixed"

    Combine an element, a specified isotope, and a compound in a bulk mass mixture. Boron
    has its own atom-basis isotopics: 80% B-10 applies to the boron atoms, not the bulk mass.

    Run from the repository root:

    ```bash
    uv run python examples/materials/nested_isotopics.py
    ```

    ```python
    """Mix elements, isotopes, and compounds while retaining nested enrichment."""

    import json

    from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

    boron_isotopics = Composition(
        basis="atom",
        components=(
            CompositionComponent(name="B-10", kind="isotope", fraction=0.8),
            CompositionComponent(name="B-11", kind="isotope", fraction=0.2),
        ),
    )
    material = MaterialDefinition(
        id="material:nested-mixture-example",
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

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Volume mixture"

    Declare compound volume fractions. Reusing the numerical fractions from the mole example
    declares a different mixture; it does not convert between bases. Volume additivity and
    bulk density are not inferred.

    Run from the repository root:

    ```bash
    uv run python examples/materials/volume_mixture.py
    ```

    ```python
    """Declare a volume-basis mixture without assuming volume additivity or density."""

    import json

    from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

    material = MaterialDefinition(
        id="material:compound-volume-example",
        composition=Composition(
            basis="volume",
            components=(
                CompositionComponent(name="H2O", kind="compound", fraction=0.75),
                CompositionComponent(name="C2H6O", kind="compound", fraction=0.25),
            ),
        ),
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

## Get full elementals and isotopics

`expand_elementals(recipe)` and `expand_isotopics(recipe)` return new, flat, normalised
compositions from any combination of elements, explicit isotopes, formulas, and nested
compositions. Natural isotope abundances from `periodictable` are assumed unless isotopes or
enrichment are explicitly supplied. Choose output `basis="atom"` (default) or `basis="mass"`.
Repeated contributions to the same species are combined, and provider/version provenance
is recorded. The authored recipe is preserved.

=== "Formula expansion"

    Expand H2O into H/O atom fractions (2/3 and 1/3) and the complete natural isotope list.
    The output includes the authored recipe and both expanded views.

    Run from the repository root:

    ```bash
    uv run python examples/materials/formula_expansion.py
    ```

    ```python
    """Expand a chemical formula into natural elemental and isotopic atom fractions."""

    import json
    from dataclasses import replace

    from common_geometry.materials import (
        Composition,
        CompositionComponent,
        MaterialDefinition,
        expand_elementals,
        expand_isotopics,
    )

    recipe = Composition(basis="mole", components=(CompositionComponent("H2O", "compound", 1),))
    material = MaterialDefinition(id="material:water-formula", composition=recipe)

    print(
        json.dumps(
            {
                "authored": material.to_dict(),
                "elementals": replace(material, composition=expand_elementals(recipe)).to_dict(),
                "isotopics": replace(material, composition=expand_isotopics(recipe)).to_dict(),
            },
            indent=2,
            allow_nan=False,
        )
    )
    ```

=== "Mixed recipe expansion"

    Expand measured masses into elemental and isotopic mass fractions. Supplied boron
    enrichment and pure C-12 remain explicit; water uses natural H/O abundances.

    Run from the repository root:

    ```bash
    uv run python examples/materials/expanded_mixture.py
    ```

    ```python
    """Expand measured mixed ingredients while preserving explicit boron enrichment."""

    import json
    from dataclasses import replace

    from common_geometry import units as u
    from common_geometry.materials import (
        Composition,
        CompositionAmount,
        MaterialDefinition,
        expand_elementals,
        expand_isotopics,
    )

    boron = Composition.from_amounts(
        basis="atom",
        components=(CompositionAmount("B-10", "isotope", 80), CompositionAmount("B-11", "isotope", 20)),
    )
    recipe = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("B", "element", 10 * u.g, composition=boron),
            CompositionAmount("C-12", "isotope", 20 * u.g),
            CompositionAmount("H2O", "compound", 70 * u.g),
        ),
    )
    material = MaterialDefinition(id="material:expanded-mixture", composition=recipe)

    # Boron retains its 80:20 atom enrichment; water uses natural H and O abundances.
    print(
        json.dumps(
            {
                "authored": material.to_dict(),
                "elementals": replace(
                    material, composition=expand_elementals(recipe, basis="mass")
                ).to_dict(),
                "isotopics": replace(
                    material, composition=expand_isotopics(recipe, basis="mass")
                ).to_dict(),
            },
            indent=2,
            allow_nan=False,
        )
    )
    ```

=== "Enriched compound"

    Specify the four B atoms and one C atom of B4C, enriching only boron. Nested elemental
    proportions must match the compound formula, so formula-unit counts remain well-defined.

    Run from the repository root:

    ```bash
    uv run python examples/materials/enriched_compound.py
    ```

    ```python
    """Expand a compound with nested elemental enrichment and explicit stoichiometry."""

    import json
    from dataclasses import replace

    from common_geometry.materials import (
        Composition,
        CompositionAmount,
        CompositionComponent,
        MaterialDefinition,
        expand_elementals,
        expand_isotopics,
    )

    boron = Composition.from_amounts(
        basis="atom",
        components=(CompositionAmount("B-10", "isotope", 80), CompositionAmount("B-11", "isotope", 20)),
    )
    compound_contents = Composition.from_amounts(
        basis="atom",
        components=(
            CompositionAmount("B", "element", 4, composition=boron),
            CompositionAmount("C", "element", 1),
        ),
    )
    recipe = Composition(
        basis="mole",
        components=(CompositionComponent("B4C", "compound", 1, composition=compound_contents),),
    )
    material = MaterialDefinition(id="material:enriched-boron-carbide", composition=recipe)

    # Four B atoms for each C atom; only B uses the supplied 80:20 enrichment.
    print(
        json.dumps(
            {
                "authored": material.to_dict(),
                "elementals": replace(material, composition=expand_elementals(recipe)).to_dict(),
                "isotopics": replace(material, composition=expand_isotopics(recipe)).to_dict(),
            },
            indent=2,
            allow_nan=False,
        )
    )
    ```

=== "Volume expansion"

    Provide a density for each volume-basis constituent. These illustrative values give
    50 g water and 40 g ethanol before chemical expansion. No bulk mixture density is assumed.

    Run from the repository root:

    ```bash
    uv run python examples/materials/volume_expansion.py
    ```

    ```python
    """Expand a volume recipe using explicit constituent densities."""

    import json
    from dataclasses import replace

    from common_geometry import units as u
    from common_geometry.materials import (
        Composition,
        CompositionAmount,
        MaterialDefinition,
        expand_elementals,
        expand_isotopics,
    )

    recipe = Composition.from_amounts(
        basis="volume",
        components=(
            CompositionAmount("H2O", "compound", 50 * u.ml, density=1 * u.g / u.cm**3),
            CompositionAmount("C2H6O", "compound", 50 * u.ml, density=0.8 * u.g / u.cm**3),
        ),
    )
    material = MaterialDefinition(id="material:volume-expansion", composition=recipe)

    # These illustrative densities give 50 g water and 40 g ethanol for expansion.
    # They do not imply a bulk mixture density or volume-additivity assumption.
    print(
        json.dumps(
            {
                "authored": material.to_dict(),
                "elementals": replace(
                    material, composition=expand_elementals(recipe, basis="mass")
                ).to_dict(),
                "isotopics": replace(
                    material, composition=expand_isotopics(recipe, basis="mass")
                ).to_dict(),
            },
            indent=2,
            allow_nan=False,
        )
    )
    ```

Unknown library identifiers must be resolved to chemistry before expansion. If a required
natural isotope distribution is unavailable, supply explicit isotopics; the helper raises an
error instead of returning a partial isotope list. Volume recipes require explicit constituent
densities even when the data library contains an elemental density estimate.

## Compression conventions

These tabs declare the same illustrative densities, temperatures, pressures, and specific
internal energies with different compression conventions. Both the value and its convention
change together. Values are authored explicitly, without EOS evaluation or automatic
conversion. Temperature and pressure are absolute; energy is per unit mass with a
model-dependent zero.

=== "Relative density change"

    `rho/rho_ref - 1` gives initial compression 0.1 and reference compression zero.
    Top-level density explicitly selects the initial state density for geometry mass reports.

    Run from the repository root:

    ```bash
    uv run python examples/materials/initial_reference_states.py
    ```

    ```python
    """Define independent starting and reference conditions with relative compression."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState

    material = MaterialDefinition(
        id="material:relative-compression-example",
        # Deliberately use the initial density for geometry mass reports.
        density=8800 * u.kg / u.m**3,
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

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

=== "Density ratio"

    `rho/rho_ref` gives initial compression 1.1 and reference compression one. An adapter
    must interpret the declared convention consistently.

    Run from the repository root:

    ```bash
    uv run python examples/materials/density_ratio_states.py
    ```

    ```python
    """Express the same illustrative conditions with a density-ratio convention."""

    import json

    from common_geometry import units as u
    from common_geometry.materials import MaterialDefinition, MaterialState

    material = MaterialDefinition(
        id="material:density-ratio-example",
        # Nominal report density is an explicit choice, independent of either state.
        density=8800 * u.kg / u.m**3,
        initial_state=MaterialState(
            density=8800 * u.kg / u.m**3,
            temperature=400 * u.K,
            pressure=2 * u.GPa,
            specific_internal_energy=10 * u.kJ / u.kg,
            compression=1.1 * u.dimensionless,
            compression_convention="rho/rho_ref",
        ),
        reference_state=MaterialState(
            density=8000 * u.kg / u.m**3,
            temperature=300 * u.K,
            pressure=0 * u.Pa,
            specific_internal_energy=0 * u.J / u.kg,
            compression=1 * u.dimensionless,
            compression_convention="rho/rho_ref",
        ),
    )

    print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
    ```

## Assign and export

Use `metadata={"material_id": material.id}` on geometry and pass the material catalogue to
`build_manifest`. The nominal top-level density controls mass; library references and
initial/reference densities remain independent declarations.

- [Assign a material to a part](material-assignment.md).
- [Export evaluated objects to CSV and JSON](object-manifest.md).
- [Place different materials in an assembly](material-location-assembly.md).
