"""Material boundary cases for dimensions, scalar values, and chemical identities."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, cast

import pytest

from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import (
    Composition,
    CompositionAmount,
    CompositionComponent,
    MaterialDefinition,
    MaterialState,
    ThermalProperties,
    expand_elementals,
    expand_isotopics,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from common_geometry.parameters.units import Quantity


@pytest.mark.parametrize(
    "value", [1, "1 kg/m3", u.Quantity([1, 2], "kg/m**3"), 1 * u.mm, float("nan") * u.kg / u.m**3]
)
def test_named_density_requires_finite_scalar_quantity(value: object) -> None:
    """Validate named density before it reaches a physical inventory report."""
    with pytest.raises(InvalidGeometryError, match="density"):
        MaterialDefinition(id="bad", density=cast("Quantity", value))


@pytest.mark.parametrize("value", [1, "1", float("inf") * u.K, 1 * u.kg])
def test_temperature_requires_finite_quantity(value: object) -> None:
    """Reject bare values and incompatible or non-finite temperatures."""
    with pytest.raises(InvalidGeometryError, match="temperature"):
        MaterialState(temperature=cast("Quantity", value))


def test_extension_property_requires_quantity() -> None:
    """Reject a bare extension property before serializing a material."""
    material = MaterialDefinition(id="bad", properties={"extension": cast("Quantity", 1)})
    with pytest.raises(InvalidGeometryError, match="unit-bearing"):
        material.to_dict()


@pytest.mark.parametrize("coefficient", [-2e-6, 0, 2e-6])
def test_signed_thermal_expansion(coefficient: float) -> None:
    """Allow materials that contract on heating while preserving inverse-temperature units."""
    thermal = ThermalProperties(expansion_coefficient=coefficient / u.K)
    assert thermal.expansion_coefficient is not None
    assert thermal.expansion_coefficient.to("1/K").magnitude == pytest.approx(coefficient)


@pytest.mark.parametrize("basis", ["invalid", ""])
def test_unknown_amount_basis(basis: str) -> None:
    """Reject unsupported amount bases even when the ingredient list is empty."""
    with pytest.raises(InvalidGeometryError, match="invalid composition basis"):
        Composition.from_amounts(basis=cast("Literal['mass']", basis), components=[])


def test_empty_formula() -> None:
    """Reject formulas that contain no atoms, including zero-count terms."""
    recipe = Composition(basis="mass", components=(CompositionComponent("H0", "compound", 1),))
    with pytest.raises(InvalidGeometryError, match="has no atoms"):
        expand_isotopics(recipe)


def test_ionic_formula_preserves_nuclear_composition() -> None:
    """Treat charge as an electronic property when counting elemental nuclei."""
    recipe = Composition(basis="mass", components=(CompositionComponent("Na{+}", "compound", 1),))
    expanded = expand_elementals(recipe)
    assert [(component.name, component.fraction) for component in expanded.components] == [
        ("Na", 1)
    ]


def test_element_alias_cannot_silently_select_an_isotope() -> None:
    """Require explicit isotope kind for a deuterium alias."""
    recipe = Composition(basis="mass", components=(CompositionComponent("D", "element", 1),))
    with pytest.raises(InvalidGeometryError, match="identifies an isotope"):
        expand_isotopics(recipe)


@pytest.mark.parametrize("expander", [expand_elementals, expand_isotopics])
def test_expansion_basis_is_explicit(expander: Callable[..., Composition]) -> None:
    """Disallow volume fractions as the flattened expansion output basis."""
    recipe = Composition(basis="mass", components=(CompositionComponent("H2O", "compound", 1),))
    with pytest.raises(InvalidGeometryError, match="expanded composition basis"):
        expander(recipe, basis="volume")


def test_volume_expansion_requires_positive_constituent_density() -> None:
    """Zero density is authorable but cannot convert constituent volumes to atom fractions."""
    recipe = Composition.from_amounts(
        basis="volume",
        components=[CompositionAmount("H2O", "compound", 1, density=0 * u.kg / u.m**3)],
    )
    with pytest.raises(InvalidGeometryError, match="finite and positive"):
        expand_isotopics(recipe)


def test_expansion_is_idempotent_and_preserves_authored_provenance() -> None:
    """Keep normalized isotope fractions and source information across repeated expansion."""
    recipe = Composition(
        basis="mass",
        components=(CompositionComponent("H2O", "compound", 1),),
        provenance={"source": "test-water"},
    )
    once = expand_isotopics(recipe)
    twice = expand_isotopics(once)
    assert {item.name: item.fraction for item in twice.components} == pytest.approx(
        {item.name: item.fraction for item in once.components}
    )
    assert twice.provenance["source"] == "test-water"
    assert recipe.provenance == {"source": "test-water"}
