"""Normalize measured recipes without confusing input amounts and output fractions."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Literal

import pytest

from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials import (
    Composition,
    CompositionAmount,
    CompositionComponent,
    MaterialDefinition,
)

if TYPE_CHECKING:
    from common_geometry.parameters.units import Quantity


def test_mixed_mass_units_normalize_and_export_as_mass_fractions() -> None:
    """Convert actual mixed masses to a shared unit before calculating fractions."""
    ingredients = (
        CompositionAmount("Fe", "element", 25 * u.g),
        CompositionAmount("Cr", "element", 0.075 * u.kg),
    )
    composition = Composition.from_amounts(basis="mass", components=iter(ingredients))
    assert [item.fraction for item in composition.components] == pytest.approx([0.25, 0.75])
    assert composition.basis == "mass"
    assert ingredients[0].amount == 25 * u.g
    material = MaterialDefinition(id="mixture", composition=composition)
    data = json.loads(json.dumps(material.to_dict(), allow_nan=False))
    assert data["composition"]["components"][1]["fraction"] == pytest.approx(0.75)
    assert data["density"] is None


@pytest.mark.parametrize(
    ("basis", "amounts"),
    [
        ("mass", (20, 80)),
        ("volume", (20 * u.ml, 0.08 * u.litre)),
        ("mole", (20 * u.millimole, 0.08 * u.mole)),
        ("atom", (20 * u.dimensionless, 80 * u.dimensionless)),
    ],
)
def test_amounts_normalize_on_each_explicit_basis(
    basis: Literal["mass", "atom", "mole", "volume"],
    amounts: tuple[Quantity | float, Quantity | float],
) -> None:
    """Normalize compatible amounts while retaining the selected composition basis."""
    composition = Composition.from_amounts(
        basis=basis,
        components=(
            CompositionAmount("Fe", "element", amounts[0]),
            CompositionAmount("Cr", "element", amounts[1]),
        ),
    )
    assert composition.basis == basis
    assert [item.fraction for item in composition.components] == pytest.approx([0.2, 0.8])


def test_zero_ingredients_are_omitted_and_large_amounts_do_not_overflow() -> None:
    """Keep zero-amount species out of output without overflowing the positive total."""
    composition = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("Fe", "element", 1e308),
            CompositionAmount("Cr", "element", 1e308),
            CompositionAmount("Ni", "element", 0),
        ),
    )
    assert [item.name for item in composition.components] == ["Fe", "Cr"]
    assert [item.fraction for item in composition.components] == pytest.approx([0.5, 0.5])


def test_mixed_kinds_retain_nested_isotopic_composition() -> None:
    """Normalize bulk ingredient masses independently of a component's enrichment basis."""
    enrichment = Composition(
        basis="atom",
        components=(
            CompositionComponent("B-10", "isotope", 0.8),
            CompositionComponent("B-11", "isotope", 0.2),
        ),
    )
    composition = Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount("B", "element", 10 * u.g, composition=enrichment),
            CompositionAmount("C-12", "isotope", 20 * u.g),
            CompositionAmount("H2O", "compound", 70 * u.g),
        ),
    )
    assert [item.fraction for item in composition.components] == pytest.approx([0.1, 0.2, 0.7])
    assert composition.components[0].composition is enrichment


@pytest.mark.parametrize(
    "amount",
    [
        -1,
        float("nan"),
        float("inf"),
        True,
        -1 * u.g,
        float("nan") * u.g,
        1 * u.m,
        u.Quantity([1, 2], "g"),
    ],
)
def test_invalid_ingredient_amounts_fail_clearly(amount: Quantity | float) -> None:
    """Reject negative, non-finite, boolean, dimensional, and array errors."""
    with pytest.raises(InvalidGeometryError, match="amount"):
        Composition.from_amounts(
            basis="mass", components=(CompositionAmount("Fe", "element", amount),)
        )


def test_empty_and_zero_total_recipes_cannot_be_normalized() -> None:
    """An absent or zero recipe has no defined fractions."""
    with pytest.raises(InvalidGeometryError, match="contain ingredients"):
        Composition.from_amounts(basis="mass", components=())
    with pytest.raises(InvalidGeometryError, match="total ingredient amount"):
        Composition.from_amounts(
            basis="mass", components=(CompositionAmount("Fe", "element", 0 * u.g),)
        )


def test_quantities_and_bare_numbers_cannot_be_mixed() -> None:
    """Never silently assume which unit a bare input uses beside measured quantities."""
    with pytest.raises(InvalidGeometryError, match="cannot mix"):
        Composition.from_amounts(
            basis="mass",
            components=(
                CompositionAmount("Fe", "element", 1 * u.kg),
                CompositionAmount("Cr", "element", 20),
            ),
        )


def test_invalid_composition_semantics_still_apply_to_amount_recipes() -> None:
    """Normalization must preserve unique constituents and valid atom-basis semantics."""
    with pytest.raises(InvalidGeometryError, match="duplicate"):
        Composition.from_amounts(
            basis="mass",
            components=(
                CompositionAmount("Fe", "element", 1),
                CompositionAmount("Fe", "element", 2),
            ),
        )
    with pytest.raises(InvalidGeometryError, match="compound fractions"):
        Composition.from_amounts(
            basis="atom", components=(CompositionAmount("H2O", "compound", 3),)
        )
