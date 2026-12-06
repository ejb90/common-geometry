"""Chemical expansion respects stoichiometry, mixture bases, and explicit enrichment."""

from __future__ import annotations

from collections import defaultdict
from typing import Literal

import pytest
from periodictable import __version__ as table_version
from periodictable import elements

from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import (
    Composition,
    CompositionAmount,
    CompositionComponent,
    MaterialDefinition,
    expand_elementals,
    expand_isotopics,
)


def _fractions(composition: Composition) -> dict[str, float]:
    return {component.name: component.fraction for component in composition.components}


def _single(name: str, kind: Literal["element", "isotope", "compound"] = "compound") -> Composition:
    return Composition(
        basis="mass",
        components=(CompositionComponent(name, kind, 1),),
    )


def test_water_formula_expands_to_elementals_and_natural_isotopics() -> None:
    """Expand formula counts, default natural abundances, and provider provenance."""
    water = _single("H2O")
    assert _fractions(expand_elementals(water)) == pytest.approx({"H": 2 / 3, "O": 1 / 3})
    isotopes = expand_isotopics(water)
    fractions = _fractions(isotopes)
    assert set(fractions) == {"H-1", "H-2", "O-16", "O-17", "O-18"}
    assert fractions["H-2"] == pytest.approx(2 / 3 * elements.H[2].abundance / 100)
    assert fractions["O-18"] == pytest.approx(1 / 3 * elements.O[18].abundance / 100)
    assert sum(fractions.values()) == pytest.approx(1)
    assert isotopes.provenance["chemistry_provider"] == "periodictable"
    assert isotopes.provenance["chemistry_version"] == table_version
    assert water.components[0].name == "H2O"
    assert water.provenance == {}


def test_explicit_formula_isotopes_do_not_revert_to_natural_abundance() -> None:
    """Bracket isotope syntax and deuterium aliases remain explicitly enriched."""
    bracket = _fractions(expand_isotopics(_single("H[2]2O")))
    alias = _fractions(expand_isotopics(_single("D2O")))
    assert bracket == pytest.approx(alias)
    assert "H-1" not in bracket
    assert bracket["H-2"] == pytest.approx(2 / 3)


@pytest.mark.parametrize("name", ["B-10", "B[10]", "10-B"])
def test_isotope_identifiers_are_canonicalized(name: str) -> None:
    """Equivalent authored isotope spellings aggregate under one canonical identity."""
    isotopics = expand_isotopics(_single(name, "isotope"))
    assert _fractions(isotopics) == {"B-10": 1}
    assert _fractions(expand_elementals(isotopics)) == {"B": 1}


def test_mass_recipe_and_mole_recipe_produce_different_atom_fractions() -> None:
    """Use molecular mass for weighed compounds, and formula units for mole amounts."""
    measured = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("H[1]2", "compound", 2 * elements.H[1].mass * u.g),
            CompositionAmount("O[16]2", "compound", 2 * elements.O[16].mass * u.g),
        ),
    )
    assert _fractions(expand_isotopics(measured)) == pytest.approx({"H-1": 0.5, "O-16": 0.5})
    moles = Composition.from_amounts(
        basis="mole",
        components=(
            CompositionAmount("H[1]2", "compound", 2 * u.mole),
            CompositionAmount("O[16]2", "compound", 1 * u.mole),
        ),
    )
    assert _fractions(expand_isotopics(moles)) == pytest.approx({"H-1": 2 / 3, "O-16": 1 / 3})


def test_atom_to_mass_conversion_uses_actual_isotope_masses() -> None:
    """Equal counts of light and heavy isotopes do not have equal mass fractions."""
    atoms = Composition.from_amounts(
        basis="atom",
        components=(CompositionAmount("H-1", "isotope", 1), CompositionAmount("H-2", "isotope", 1)),
    )
    mass = _fractions(expand_isotopics(atoms, basis="mass"))
    expected = elements.H[2].mass / (elements.H[1].mass + elements.H[2].mass)
    assert mass["H-2"] == pytest.approx(expected)
    assert _fractions(expand_isotopics(expand_isotopics(atoms, basis="mass"))) == pytest.approx(
        {"H-1": 0.5, "H-2": 0.5}
    )


def test_nested_element_enrichment_is_preserved_in_a_mixed_recipe() -> None:
    """Natural abundance applies only where explicit isotopics have not been supplied."""
    enriched = Composition.from_amounts(
        basis="atom",
        components=(
            CompositionAmount("B-10", "isotope", 80),
            CompositionAmount("B-11", "isotope", 20),
        ),
    )
    mixture = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("B", "element", 10 * u.g, composition=enriched),
            CompositionAmount("C-12", "isotope", 20 * u.g),
            CompositionAmount("H2O", "compound", 70 * u.g),
        ),
    )
    result = _fractions(expand_isotopics(mixture))
    assert result["B-10"] / (result["B-10"] + result["B-11"]) == pytest.approx(0.8)
    assert "C-13" not in result
    assert "H-2" in result
    elemental_mass = _fractions(expand_elementals(mixture, basis="mass"))
    assert elemental_mass["B"] == pytest.approx(0.1)
    assert elemental_mass["C"] == pytest.approx(0.2)
    isotopic_mass = _fractions(expand_isotopics(mixture, basis="mass"))
    grouped: dict[str, float] = defaultdict(float)
    for name, fraction in isotopic_mass.items():
        grouped[name.split("-")[0]] += fraction
    assert dict(grouped) == pytest.approx(elemental_mass)


def test_nested_compound_uses_formula_unit_size_for_parent_mole_fractions() -> None:
    """Nested composition describes enrichment while the formula fixes molecular counts."""
    water_contents = Composition(
        basis="atom",
        components=(
            CompositionComponent("H-2", "isotope", 2 / 3),
            CompositionComponent("O-16", "isotope", 1 / 3),
        ),
    )
    mixture = Composition(
        basis="mole",
        components=(
            CompositionComponent("H2O", "compound", 0.5, composition=water_contents),
            CompositionComponent("C-12", "isotope", 0.5),
        ),
    )
    assert _fractions(expand_isotopics(mixture)) == pytest.approx(
        {"H-2": 0.5, "O-16": 0.25, "C-12": 0.25}
    )


def test_volume_mixtures_require_and_use_constituent_densities() -> None:
    """Convert volume fractions to mass fractions before chemical expansion."""
    missing = Composition(basis="volume", components=(CompositionComponent("H-1", "isotope", 1),))
    with pytest.raises(InvalidGeometryError, match="density required"):
        expand_isotopics(missing)
    volumes = Composition.from_amounts(
        basis="volume",
        components=(
            CompositionAmount("H-1", "isotope", 1 * u.ml, density=1 * u.g / u.cm**3),
            CompositionAmount("C-12", "isotope", 1 * u.ml, density=3 * u.g / u.cm**3),
        ),
    )
    assert _fractions(expand_isotopics(volumes, basis="mass")) == pytest.approx(
        {"H-1": 0.25, "C-12": 0.75}
    )
    assert volumes.components[0].density is not None


def test_elements_without_natural_abundances_require_explicit_isotopics() -> None:
    """Do not fabricate a natural isotope distribution when the data table has none."""
    technetium = _single("Tc", "element")
    assert _fractions(expand_elementals(technetium)) == {"Tc": 1}
    with pytest.raises(InvalidGeometryError, match="natural isotope abundances unavailable"):
        expand_isotopics(technetium)


@pytest.mark.parametrize(
    ("name", "kind"),
    [("unknown", "compound"), ("Xx", "element"), ("B-999", "isotope"), ("Fe", "isotope")],
)
def test_unknown_chemical_identities_fail_at_expansion(
    name: str, kind: Literal["element", "isotope", "compound"]
) -> None:
    """Opaque library identifiers remain authorable but cannot expand without chemistry."""
    composition = _single(name, kind)
    with pytest.raises(InvalidGeometryError):
        expand_isotopics(composition)


@pytest.mark.parametrize(("name", "kind"), [("B", "element"), ("H2O", "compound")])
def test_inconsistent_nested_chemistry_is_rejected(
    name: str, kind: Literal["element", "isotope", "compound"]
) -> None:
    """Require enrichment to match its element or compound stoichiometry."""
    hydrogen = Composition(basis="atom", components=(CompositionComponent("H-1", "isotope", 1),))
    composition = Composition(
        basis="mass", components=(CompositionComponent(name, kind, 1, composition=hydrogen),)
    )
    with pytest.raises(InvalidGeometryError, match="nested composition"):
        expand_isotopics(composition)


def test_expanded_provenance_survives_material_export() -> None:
    """Keep the abundance-provider version in portable material reports."""
    material = MaterialDefinition(id="water", composition=expand_isotopics(_single("H2O")))
    assert material.to_dict()["composition"]["provenance"]["chemistry_version"] == table_version


def test_nested_mass_enrichment_preserves_weighed_isotope_fractions() -> None:
    """An element can carry mass-basis isotope enrichment inside an atom-basis recipe."""
    enrichment = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("B-10", "isotope", 1 * u.g),
            CompositionAmount("B-11", "isotope", 1 * u.g),
        ),
    )
    recipe = Composition(
        basis="atom", components=(CompositionComponent("B", "element", 1, composition=enrichment),)
    )
    assert _fractions(expand_isotopics(recipe, basis="mass")) == pytest.approx(
        {"B-10": 0.5, "B-11": 0.5}
    )
    ratio = (1 / elements.B[10].mass) / (1 / elements.B[10].mass + 1 / elements.B[11].mass)
    assert _fractions(expand_isotopics(recipe))["B-10"] == pytest.approx(ratio)


def test_volume_compound_recipe_matches_equivalent_measured_masses() -> None:
    """Apply densities before formula expansion across different compound stoichiometries."""
    volumes = Composition.from_amounts(
        basis="volume",
        components=(
            CompositionAmount("H2O", "compound", 50 * u.ml, density=1 * u.g / u.cm**3),
            CompositionAmount("C2H6O", "compound", 50 * u.ml, density=0.8 * u.g / u.cm**3),
        ),
    )
    masses = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("H2O", "compound", 50 * u.g),
            CompositionAmount("C2H6O", "compound", 40 * u.g),
        ),
    )
    assert _fractions(expand_isotopics(volumes)) == pytest.approx(
        _fractions(expand_isotopics(masses))
    )
    assert _fractions(expand_elementals(volumes, basis="mass")) == pytest.approx(
        _fractions(expand_elementals(masses, basis="mass"))
    )


def test_expansion_aggregates_equivalent_isotope_aliases() -> None:
    """Different authored spellings of the same nuclide must become one output entry."""
    recipe = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("B-10", "isotope", 1),
            CompositionAmount("10-B", "isotope", 2),
        ),
    )
    assert _fractions(expand_isotopics(recipe)) == {"B-10": 1}


def test_nested_composition_cannot_override_formula_isotope_constraints() -> None:
    """A declared enriched formula cannot silently become a different isotope recipe."""
    contents = Composition(
        basis="atom",
        components=(
            CompositionComponent("H-1", "isotope", 2 / 3),
            CompositionComponent("O-16", "isotope", 1 / 3),
        ),
    )
    recipe = Composition(
        basis="mass",
        components=(CompositionComponent("H[2]2O", "compound", 1, composition=contents),),
    )
    with pytest.raises(InvalidGeometryError, match="contradicts explicit isotope"):
        expand_isotopics(recipe)


def test_complete_nested_recipe_can_resolve_a_project_specific_compound_label() -> None:
    """A known nested recipe supplies sufficient chemistry for mass-based parent mixing."""
    contents = Composition(
        basis="atom",
        components=(
            CompositionComponent("H-1", "isotope", 0.5),
            CompositionComponent("C-12", "isotope", 0.5),
        ),
    )
    recipe = Composition(
        basis="mass",
        components=(CompositionComponent("project-binder", "compound", 1, composition=contents),),
    )
    assert _fractions(expand_isotopics(recipe)) == pytest.approx({"H-1": 0.5, "C-12": 0.5})
    unknown_formula_unit = Composition(basis="mole", components=recipe.components)
    with pytest.raises(InvalidGeometryError, match="formula-unit definition"):
        expand_isotopics(unknown_formula_unit)
