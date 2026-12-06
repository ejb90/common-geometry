"""Unit-aware materials, compositions, and external modelling references."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, fields, is_dataclass
from math import fsum, isclose, isfinite
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Literal, cast

import pint

from common_geometry.exceptions import InvalidGeometryError

if TYPE_CHECKING:
    from common_geometry.parameters.units import Quantity


_MAX_POISSON_RATIO = 0.5


def _require(condition: bool, message: str) -> None:  # ruff: ignore[boolean-type-hint-positional-argument] - internal assertion helper.
    if not condition:
        raise InvalidGeometryError(message)


def _text(value: object, label: str) -> None:
    _require(isinstance(value, str) and bool(value.strip()), f"{label} must be non-empty")


def _quantity(value: object, unit: str, label: str) -> float:
    if not isinstance(value, pint.Quantity):
        message = f"{label} must be a unit-bearing quantity"
        raise InvalidGeometryError(message)
    try:
        raw = value.to(unit).magnitude
        _require(getattr(raw, "ndim", 0) == 0, f"{label} must be scalar")
        magnitude = float(cast("float", raw))
    except (pint.DimensionalityError, TypeError, ValueError) as error:
        message = f"{label} must be a scalar quantity compatible with {unit}"
        raise InvalidGeometryError(message) from error
    _require(isfinite(magnitude), f"{label} must be finite")
    return magnitude


def _fraction(value: object) -> None:
    valid = (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and isfinite(value)
        and 0 < value <= 1
    )
    _require(valid, "component fraction must be finite and in (0, 1]")


def _nonnegative(record: object, dimensions: Mapping[str, str]) -> None:
    for key, unit in dimensions.items():
        value = getattr(record, key)
        if value is not None:
            _require(_quantity(value, unit, key) >= 0, f"{key} must be non-negative")


def _quantity_data(value: object) -> dict[str, float | str]:
    if not isinstance(value, pint.Quantity):
        message = "material properties must be unit-bearing quantities"
        raise InvalidGeometryError(message)
    return {
        "value": _quantity(value, str(value.units), "material property"),
        "unit": str(value.units),
    }


def _data(value: Any) -> Any:  # ruff: ignore[any-type] - recursive JSON conversion.
    if isinstance(value, pint.Quantity):
        return _quantity_data(value)
    if is_dataclass(value) and not isinstance(value, type):
        return {item.name: _data(getattr(value, item.name)) for item in fields(value)}
    if isinstance(value, Mapping):
        return {key: _data(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_data(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class CompositionComponent:
    """One isotope, element, or compound with a fraction in its parent's basis.

    Names are authored identifiers (e.g. ``U-235``, ``Fe``, ``H2O``). Expansion helpers
    interpret chemical identities on request. A nested composition can describe enriched
    elements or compound constituents. Density is required for volume-basis expansion.
    """

    name: str
    kind: Literal["isotope", "element", "compound"]
    fraction: float
    composition: Composition | None = None
    density: Quantity | None = None

    def __post_init__(self) -> None:
        """Validate the authored values."""
        _text(self.name, "component name")
        _nonnegative(self, {"density": "kg / m**3"})
        _require(self.kind in {"isotope", "element", "compound"}, "invalid component kind")
        _fraction(self.fraction)
        _require(
            self.kind != "isotope" or self.composition is None,
            "an isotope cannot have a nested composition",
        )


@dataclass(frozen=True, slots=True)
class CompositionAmount:
    """An ingredient amount to normalize into a composition fraction.

    ``amount`` may be a scalar Pint quantity (such as grams) or a bare relative amount.
    One recipe must use quantities throughout or bare relative amounts throughout. The
    factory converts compatible units for its basis and omits zero-amount ingredients.
    """

    name: str
    kind: Literal["isotope", "element", "compound"]
    amount: Quantity | float
    composition: Composition | None = None
    density: Quantity | None = None

    def __post_init__(self) -> None:
        """Validate identity; dimensional amounts are checked against the recipe basis."""
        _text(self.name, "component name")
        _nonnegative(self, {"density": "kg / m**3"})
        _require(self.kind in {"isotope", "element", "compound"}, "invalid component kind")
        _require(
            self.kind != "isotope" or self.composition is None,
            "an isotope cannot have a nested composition",
        )


def _ingredient_amount(value: object, unit: str) -> float:
    if isinstance(value, pint.Quantity):
        amount = _quantity(value, unit, "ingredient amount")
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        amount = float(value)
    else:
        message = "ingredient amounts must be scalar quantities or relative numbers"
        raise InvalidGeometryError(message)
    _require(isfinite(amount) and amount >= 0, "ingredient amounts must be finite and non-negative")
    return amount


@dataclass(frozen=True, slots=True)
class Composition:
    """A complete mixture on one explicit basis; fractions must sum to one.

    Mass, mole, and volume fractions may mix kinds. Atom fractions describe only elements
    and isotopes. Each nested composition has its own basis and normalization.
    Use ``from_amounts`` to normalize measured quantities or relative amounts. The direct
    constructor accepts already-normalized fractions. Chemistry expansion and conversion
    to elemental/isotopic atom or mass fractions are explicit helper operations.
    """

    basis: Literal["mass", "atom", "mole", "volume"]
    components: tuple[CompositionComponent, ...]
    provenance: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate the authored values."""
        object.__setattr__(self, "components", tuple(self.components))
        object.__setattr__(self, "provenance", MappingProxyType(dict(self.provenance)))
        _require(self.basis in {"mass", "atom", "mole", "volume"}, "invalid composition basis")
        _require(bool(self.components), "composition must contain components")
        identities = [(item.kind, item.name) for item in self.components]
        _require(len(set(identities)) == len(identities), "duplicate composition component")
        _require(
            isclose(sum(item.fraction for item in self.components), 1.0, rel_tol=0, abs_tol=1e-8),
            "composition fractions must sum to one",
        )
        _require(
            self.basis != "atom" or all(item.kind != "compound" for item in self.components),
            "compound fractions require mass, mole, or volume basis",
        )

    @classmethod
    def from_amounts(
        cls,
        *,
        basis: Literal["mass", "atom", "mole", "volume"],
        components: Iterable[CompositionAmount],
    ) -> Composition:
        """Normalize measured ingredient amounts or relative numbers into fractions.

        Args:
            basis: Mass (kg), atom counts (dimensionless), mole (mol), or volume (m³).
            components: Ingredients using compatible quantities throughout, or bare relative
                numbers throughout. Quantities may use different units on the same basis.

        Returns:
            A composition with fractions summing to one. Zero amounts are omitted; nested
            compositions are retained. Inputs are not mutated. No chemistry data is needed.

        Raises:
            InvalidGeometryError: If the basis, amounts, units, identities, or resulting
                composition are invalid, or the total amount is zero.
        """
        basis_units = {"mass": "kg", "atom": "", "mole": "mol", "volume": "m**3"}
        if basis not in basis_units:
            message = "invalid composition basis"
            raise InvalidGeometryError(message)
        ingredients = tuple(components)
        if not ingredients:
            message = "composition must contain ingredients"
            raise InvalidGeometryError(message)
        quantities = [isinstance(item.amount, pint.Quantity) for item in ingredients]
        if any(quantities) and not all(quantities):
            message = "cannot mix unit-bearing quantities and bare relative ingredient amounts"
            raise InvalidGeometryError(message)
        amounts = [_ingredient_amount(item.amount, basis_units[basis]) for item in ingredients]
        scale = max(amounts)
        if scale == 0:
            message = "total ingredient amount must be positive"
            raise InvalidGeometryError(message)
        # Scale before summing so large finite relative amounts do not overflow.
        scaled = [amount / scale for amount in amounts]
        total = fsum(scaled)
        return cls(
            basis=basis,
            components=tuple(
                CompositionComponent(
                    name=item.name,
                    kind=item.kind,
                    fraction=amount / total,
                    composition=item.composition,
                    density=item.density,
                )
                for item, amount, original in zip(ingredients, scaled, amounts, strict=True)
                if original > 0
            ),
        )


@dataclass(frozen=True, slots=True)
class MechanicalProperties:
    """Optional isotropic scalar mechanical data at the material's reference conditions."""

    elastic_modulus: Quantity | None = None
    poisson_ratio: Quantity | None = None
    shear_modulus: Quantity | None = None
    bulk_modulus: Quantity | None = None
    yield_strength: Quantity | None = None
    ultimate_strength: Quantity | None = None

    def __post_init__(self) -> None:
        """Validate the authored values."""
        _nonnegative(
            self,
            dict.fromkeys(
                (
                    "elastic_modulus",
                    "shear_modulus",
                    "bulk_modulus",
                    "yield_strength",
                    "ultimate_strength",
                ),
                "Pa",
            ),
        )
        if self.poisson_ratio is not None:
            ratio = _quantity(self.poisson_ratio, "", "poisson_ratio")
            _require(
                -1 < ratio < _MAX_POISSON_RATIO,
                "isotropic Poisson ratio must be between -1 and 0.5",
            )


@dataclass(frozen=True, slots=True)
class ThermalProperties:
    """Optional scalar thermal data; expansion may be negative."""

    conductivity: Quantity | None = None
    specific_heat: Quantity | None = None
    expansion_coefficient: Quantity | None = None
    melting_temperature: Quantity | None = None

    def __post_init__(self) -> None:
        """Validate the authored values."""
        _nonnegative(
            self,
            {
                "conductivity": "W / m / K",
                "specific_heat": "J / kg / K",
                "melting_temperature": "K",
            },
        )
        if self.expansion_coefficient is not None:
            _quantity(self.expansion_coefficient, "1 / K", "expansion_coefficient")


@dataclass(frozen=True, slots=True)
class ModellingReference:
    """External material name and library for a particular code and constitutive model.

    This is declarative data: libraries are never imported or fetched automatically.
    Options hold code-specific string settings, e.g. a cross-section suffix.
    """

    code: str
    name: str
    library: str
    library_version: str | None = None
    library_uri: str | None = None
    model: str | None = None
    options: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate the authored values."""
        for key in ("code", "name", "library"):
            _text(getattr(self, key), key)
        for key, value in self.options.items():
            _text(key, "option key")
            _text(value, "option value")
        object.__setattr__(self, "options", MappingProxyType(dict(self.options)))


@dataclass(frozen=True, slots=True)
class MaterialState:
    """Nullable thermodynamic conditions for an initial or reference state.

    Pressure and temperature are absolute. Specific internal energy is per unit mass and
    may be negative because its zero is model-dependent. Compression is dimensionless;
    supplying a value requires an explicit convention such as ``rho/rho_ref - 1``.
    No compression conversion or equation-of-state calculation is performed.

    Density describes this state independently of nominal density used by geometry reports.
    None leaves a value unspecified for a library or consuming adapter; the core does not
    calculate or fetch missing values.
    """

    density: Quantity | None = None
    temperature: Quantity | None = None
    pressure: Quantity | None = None
    specific_internal_energy: Quantity | None = None
    compression: Quantity | None = None
    compression_convention: str | None = None

    def __post_init__(self) -> None:
        """Validate supplied thermodynamic conditions and compression convention."""
        _nonnegative(self, {"density": "kg / m**3", "temperature": "K", "pressure": "Pa"})
        if self.specific_internal_energy is not None:
            _quantity(self.specific_internal_energy, "J / kg", "specific_internal_energy")
        if self.compression_convention is not None:
            _text(self.compression_convention, "compression_convention")
        if self.compression is not None:
            _quantity(self.compression, "", "compression")
            _text(self.compression_convention, "compression_convention")


@dataclass(frozen=True, slots=True)
class MaterialDefinition:
    """A material's identity, bulk state, optional domain data, and provenance.

    Only ``id`` is required; None means unknown or unspecified. Named bulk values and all
    optional property groups use scalar Pint quantities. ``properties`` remains available
    for specialized quantities and older definitions, including legacy density entries.
    Physical values and extension entries may be None when supplied by an external library.
    Initial and reference states are independent declarations. The nominal density is used
    for geometry reports. Library references never resolve or replace values here.
    """

    id: str
    properties: Mapping[str, Quantity | None] = field(default_factory=dict)
    source_uri: str | None = None
    source_version: str | None = None
    name: str | None = None
    description: str | None = None
    density: Quantity | None = None
    initial_state: MaterialState | None = None
    reference_state: MaterialState | None = None
    state: Literal["solid", "liquid", "gas", "plasma"] | None = None
    composition: Composition | None = None
    mechanical: MechanicalProperties | None = None
    thermal: ThermalProperties | None = None
    modelling: tuple[ModellingReference, ...] = ()

    def __post_init__(self) -> None:
        """Validate the authored values."""
        _text(self.id, "material id")
        _nonnegative(self, {"density": "kg / m**3"})
        _require(self.state in {None, "solid", "liquid", "gas", "plasma"}, "invalid material state")
        if self.density is not None and self.properties.get("density") is not None:
            legacy = _quantity(self.properties["density"], "kg / m**3", "density")
            _require(
                isclose(legacy, float(self.density.to("kg / m**3").magnitude)),
                "density conflicts with properties['density']",
            )
        object.__setattr__(self, "properties", MappingProxyType(dict(self.properties)))
        object.__setattr__(self, "modelling", tuple(self.modelling))

    @property
    def resolved_density(self) -> Quantity | None:
        """Named density, falling back to the legacy property entry."""
        return self.density if self.density is not None else self.properties.get("density")

    def to_dict(self) -> dict[str, Any]:
        """Return all material data as JSON-compatible fields with explicit units.

        Returns:
            Nested records with quantities encoded as value/unit pairs. The properties
            mapping also includes named density for compatibility with tabular reports.
        """
        for key, value in self.properties.items():
            _text(key, "property name")
            if value is not None:
                _quantity_data(value)
        data: dict[str, Any] = _data(self)
        if self.resolved_density is not None:
            data["properties"]["density"] = _data(self.resolved_density)
        return data
