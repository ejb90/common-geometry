"""The project-wide Pint registry and dimensional coercion helpers."""

from __future__ import annotations

from numbers import Real
from typing import Any, TypeAlias, cast

import pint

from common_geometry.exceptions import InvalidGeometryError

units: pint.UnitRegistry[Any] = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
# Pint is generic to mypy but already specialized in ty's source analysis.
Quantity: TypeAlias = pint.Quantity[Any]  # ty: ignore[not-subscriptable]
Unit: TypeAlias = pint.Unit


def as_length(value: object, *, default_unit: Unit | None = None) -> Quantity:
    """Resolve an authored value into a length quantity.

    Explicit quantities retain their units. Bare non-zero values require ``default_unit``;
    bare zero is accepted as a dimensional convenience and uses metres when no context is
    supplied.

    Args:
        value: Pint quantity or real numeric value.
        default_unit: Unit used to interpret a bare number.

    Returns:
        A length quantity in its authored or resolved unit.

    Raises:
        InvalidGeometryError: If the value is not a length or lacks a required unit context.
    """
    if isinstance(value, pint.Quantity):
        quantity = value
    elif isinstance(value, Real):
        if value == 0:
            quantity = units.Quantity(value, default_unit or units.metre)
        elif default_unit is not None:
            quantity = units.Quantity(value, default_unit)
        else:
            message = "bare non-zero lengths require an explicit units= context"
            raise InvalidGeometryError(message)
    else:
        message = f"expected a length quantity, got {type(value).__name__}"
        raise InvalidGeometryError(message)

    try:
        quantity.to(units.metre)
    except pint.DimensionalityError as error:
        message = f"expected a length, got {quantity.dimensionality}"
        raise InvalidGeometryError(message) from error
    return quantity


def as_point(
    value: tuple[object, ...], *, default_unit: Unit | None = None
) -> tuple[Quantity, ...]:
    """Validate and resolve a Cartesian point.

    Args:
        value: One, two, or three authored coordinate values.
        default_unit: Unit used to interpret bare coordinates.

    Returns:
        Resolved coordinates with length dimensions.

    Raises:
        InvalidGeometryError: If the embedding dimension or a coordinate is invalid.
    """
    maximum_embedding_dimension = 3
    if not 1 <= len(value) <= maximum_embedding_dimension:
        message = "points must contain one, two, or three coordinates"
        raise InvalidGeometryError(message)
    return tuple(as_length(component, default_unit=default_unit) for component in value)


def as_angle(value: object) -> Quantity:
    """Resolve an angle, interpreting bare numbers as degrees.

    Args:
        value: Pint angular quantity or a real number in degrees.

    Returns:
        An angular quantity, retaining explicitly authored units.

    Raises:
        InvalidGeometryError: If ``value`` is not an angle.

    Examples:
        >>> as_angle(90).to(units.degree).magnitude
        90
        >>> as_angle(3.141592653589793 * units.radian).to(units.degree).magnitude
        180.0
    """
    if isinstance(value, pint.Quantity):
        quantity = value
    elif isinstance(value, Real):
        quantity = units.Quantity(value, units.degree)
    else:
        message = f"expected an angle quantity, got {type(value).__name__}"
        raise InvalidGeometryError(message)
    try:
        quantity.to(units.radian)
    except pint.DimensionalityError as error:
        message = f"expected an angle, got {quantity.dimensionality}"
        raise InvalidGeometryError(message) from error
    return quantity


def as_factor(value: object) -> float:
    """Resolve a positive dimensionless scale factor.

    Args:
        value: A real number or dimensionless Pint quantity.

    Returns:
        A positive floating-point scale factor.

    Raises:
        InvalidGeometryError: If ``value`` is non-numeric, dimensional, or non-positive.
    """
    if isinstance(value, pint.Quantity):
        try:
            magnitude = cast("float", value.to(units.dimensionless).magnitude)
            factor = float(magnitude)
        except pint.DimensionalityError as error:
            message = "scale factors must be dimensionless"
            raise InvalidGeometryError(message) from error
    elif isinstance(value, Real):
        factor = float(value)
    else:
        message = f"expected a scale factor, got {type(value).__name__}"
        raise InvalidGeometryError(message)
    if factor <= 0:
        message = "scale factors must be positive"
        raise InvalidGeometryError(message)
    return factor
