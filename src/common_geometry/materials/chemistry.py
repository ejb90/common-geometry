"""Expand declarative mixtures using bundled periodictable chemical data."""

from __future__ import annotations

import re
from collections import defaultdict
from math import fsum, isclose, isfinite
from typing import TYPE_CHECKING, Literal

from periodictable import __version__ as table_version
from periodictable import elements
from periodictable.core import Element, Ion, Isotope
from periodictable.formulas import formula
from pyparsing import ParseBaseException

from common_geometry.exceptions import InvalidGeometryError
from common_geometry.materials.records import Composition, CompositionComponent, _quantity

if TYPE_CHECKING:
    from collections.abc import Mapping

Atom = Element | Isotope


def _positive(value: float, label: str) -> float:
    if not isfinite(value) or value <= 0:
        message = f"{label} must be finite and positive"
        raise InvalidGeometryError(message)
    return value


def _mass(atom: Atom) -> float:
    try:
        mass = float(atom.mass)
    except (AttributeError, TypeError, ValueError) as error:
        message = f"atomic mass unavailable for {atom}"
        raise InvalidGeometryError(message) from error
    return _positive(mass, f"atomic mass of {atom}")


def _symbol(atom: Atom) -> str:
    return atom.element.symbol if isinstance(atom, Isotope) else atom.symbol


def _element(name: str) -> Element:
    try:
        atom = elements.symbol(name)
    except ValueError as error:
        message = f"unknown element symbol: {name!r}"
        raise InvalidGeometryError(message) from error
    if isinstance(atom, Isotope):
        message = f"{name!r} identifies an isotope; use kind='isotope'"
        raise InvalidGeometryError(message)
    return atom


def _isotope(name: str) -> Isotope:
    match = re.fullmatch(r"([A-Z][a-z]?)(?:-(\d+)|\[(\d+)\])", name)
    lookup = f"{match[2] or match[3]}-{match[1]}" if match else name
    try:
        atom = elements.isotope(lookup)
    except (ValueError, KeyError) as error:
        message = f"unknown isotope: {name!r}"
        raise InvalidGeometryError(message) from error
    if not isinstance(atom, Isotope):
        message = f"an explicit isotope is required: {name!r}"
        raise InvalidGeometryError(message)
    _mass(atom)
    return atom


def _formula_atoms(name: str) -> dict[Atom, float]:
    try:
        parsed = formula(name)
    except (ValueError, ParseBaseException) as error:
        message = f"invalid compound formula: {name!r}"
        raise InvalidGeometryError(message) from error
    atoms: dict[Atom, float] = defaultdict(float)
    for item, count in parsed.atoms.items():
        # Elemental/isotopic composition counts nuclei using neutral atomic masses.
        atom = item.element if isinstance(item, Ion) else item
        amount = float(count)
        if amount == 0:
            continue
        atoms[atom] += _positive(amount, f"atom count in {name!r}")
    if not atoms:
        message = f"compound formula has no atoms: {name!r}"
        raise InvalidGeometryError(message)
    return dict(atoms)


def _natural_atoms(atom: Atom, *, require_isotopes: bool) -> dict[Atom, float]:
    if isinstance(atom, Isotope):
        _mass(atom)
        return {atom: 1.0}
    abundances = {isotope: float(isotope.abundance) for isotope in atom if isotope.abundance > 0}
    if not abundances:
        if require_isotopes:
            message = f"natural isotope abundances unavailable for {atom.symbol}; supply isotopics"
            raise InvalidGeometryError(message)
        _mass(atom)
        return {atom: 1.0}
    total = fsum(abundances.values())
    for isotope in abundances:
        _mass(isotope)
    return {isotope: amount / total for isotope, amount in abundances.items()}


def _element_fractions(atoms: Mapping[Atom, float]) -> dict[str, float]:
    grouped: dict[str, float] = defaultdict(float)
    total = fsum(atoms.values())
    for atom, count in atoms.items():
        grouped[_symbol(atom)] += count / total
    return dict(grouped)


def _nested_atoms(
    component: CompositionComponent, *, require_isotopes: bool, formula_units: bool
) -> dict[Atom, float]:
    nested = component.composition
    if nested is None:
        message = "nested composition is required"
        raise InvalidGeometryError(message)
    atoms = _atom_fractions(nested, require_isotopes=require_isotopes)
    if component.kind == "element":
        symbol = _element(component.name).symbol
        if set(_element_fractions(atoms)) != {symbol}:
            message = f"nested composition of {symbol} must contain only that element"
            raise InvalidGeometryError(message)
        return atoms  # One entity is one atom of the enriched element.
    try:
        authored = _formula_atoms(component.name)
    except InvalidGeometryError as error:
        if not formula_units:
            # A complete nested recipe supplies atom ratios for mass/volume mixing even
            # when the compound is a project-specific label rather than a formula.
            return atoms
        message = f"mole-basis compound requires a formula-unit definition: {component.name!r}"
        raise InvalidGeometryError(message) from error
    expected = _element_fractions(authored)
    actual = _element_fractions(atoms)
    if set(expected) != set(actual) or any(
        not isclose(actual[key], value, rel_tol=0, abs_tol=1e-8) for key, value in expected.items()
    ):
        message = f"nested composition does not match formula stoichiometry: {component.name!r}"
        raise InvalidGeometryError(message)
    count = fsum(authored.values())
    for atom, minimum in authored.items():
        if isinstance(atom, Isotope) and atoms.get(atom, 0) * count < minimum - 1e-8:
            message = f"nested composition contradicts explicit isotope in {component.name!r}"
            raise InvalidGeometryError(message)
    return {atom: fraction * count for atom, fraction in atoms.items()}


def _component_atoms(
    component: CompositionComponent, *, require_isotopes: bool, formula_units: bool
) -> dict[Atom, float]:
    if component.composition is not None:
        return _nested_atoms(
            component, require_isotopes=require_isotopes, formula_units=formula_units
        )
    if component.kind == "isotope":
        return {_isotope(component.name): 1.0}
    if component.kind == "element":
        return _natural_atoms(_element(component.name), require_isotopes=require_isotopes)
    atoms: dict[Atom, float] = defaultdict(float)
    for atom, count in _formula_atoms(component.name).items():
        for isotope, fraction in _natural_atoms(atom, require_isotopes=require_isotopes).items():
            atoms[isotope] += count * fraction
    return dict(atoms)


def _atom_fractions(composition: Composition, *, require_isotopes: bool) -> dict[Atom, float]:
    contributions: dict[Atom, list[float]] = defaultdict(list)
    for component in composition.components:
        atoms = _component_atoms(
            component,
            require_isotopes=require_isotopes,
            formula_units=composition.basis == "mole",
        )
        weight = component.fraction
        if composition.basis == "volume":
            if component.density is None:
                message = f"constituent density required for volume expansion: {component.name!r}"
                raise InvalidGeometryError(message)
            density = _quantity(component.density, "kg / m**3", "constituent density")
            weight *= _positive(density, "constituent density")
        if composition.basis in {"mass", "volume"}:
            weight /= _positive(
                fsum(count * _mass(atom) for atom, count in atoms.items()), "molar mass"
            )
        elif composition.basis == "atom":
            weight /= fsum(atoms.values())
        # Mole fractions count formula units for compounds and atoms for elements/isotopes.
        for atom, count in atoms.items():
            contributions[atom].append(count * weight)
    totals = {atom: fsum(values) for atom, values in contributions.items()}
    total = _positive(fsum(totals.values()), "expanded atom total")
    return {atom: count / total for atom, count in totals.items()}


def _expand(
    composition: Composition,
    *,
    kind: Literal["element", "isotope"],
    basis: Literal["atom", "mass"],
) -> Composition:
    if basis not in {"atom", "mass"}:
        message = "expanded composition basis must be 'atom' or 'mass'"
        raise InvalidGeometryError(message)
    atoms = _atom_fractions(composition, require_isotopes=kind == "isotope")
    amounts: dict[tuple[int, int, str], list[float]] = defaultdict(list)
    for atom, fraction in atoms.items():
        element = atom.element if isinstance(atom, Isotope) else atom
        number = atom.isotope if isinstance(atom, Isotope) and kind == "isotope" else 0
        name = f"{element.symbol}-{number}" if number else element.symbol
        amount = fraction * _mass(atom) if basis == "mass" else fraction
        amounts[element.number, number, name].append(amount)
    totals = {key: fsum(values) for key, values in amounts.items()}
    total = _positive(fsum(totals.values()), "expanded composition total")
    return Composition(
        basis=basis,
        components=tuple(
            CompositionComponent(name=key[2], kind=kind, fraction=totals[key] / total)
            for key in sorted(totals)
        ),
        provenance={
            **composition.provenance,
            "chemistry_provider": "periodictable",
            "chemistry_version": table_version,
            "expansion": kind,
        },
    )


def expand_elementals(
    composition: Composition, *, basis: Literal["atom", "mass"] = "atom"
) -> Composition:
    """Flatten a mixture into normalized elemental atom or mass fractions.

    Args:
        composition: Mixed isotopes, elements, and formulas, including nested enrichment.
        basis: Output atom fractions (default) or mass fractions.

    Returns:
        A new flat composition with canonical element symbols and chemistry-data provenance.
        Natural abundances are used where available; explicit isotopics retain their masses.

    Raises:
        InvalidGeometryError: If identities, stoichiometry, or masses cannot be resolved, or
            a volume-basis constituent lacks a positive density.
    """
    return _expand(composition, kind="element", basis=basis)


def expand_isotopics(
    composition: Composition, *, basis: Literal["atom", "mass"] = "atom"
) -> Composition:
    """Flatten a mixture into normalized isotopic atom or mass fractions.

    Args:
        composition: Mixed isotopes, elements, and formulas, including nested enrichment.
        basis: Output atom fractions (default) or mass fractions.

    Returns:
        A new flat composition with canonical isotope names and chemistry-data provenance.
        Unspecified isotope distributions use periodictable natural abundances. Explicit
        isotope identities and enrichment are preserved. No library is fetched.

    Raises:
        InvalidGeometryError: If natural abundances, identities, stoichiometry, or masses
            cannot be resolved, or a volume-basis constituent lacks a positive density.
    """
    return _expand(composition, kind="isotope", basis=basis)
