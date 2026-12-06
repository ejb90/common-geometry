"""Dimensional coercion contracts, including mixed units and invalid inputs."""

from __future__ import annotations

from math import pi

import pytest

from common_geometry import units as u
from common_geometry.exceptions import InvalidGeometryError
from common_geometry.parameters.units import as_angle, as_factor, as_length, as_point


@pytest.mark.parametrize("value", [0, 0.0, -0.0])
def test_zero_length_without_context(value: float) -> None:
    """Interpret bare zero as a dimensional origin in metres."""
    assert as_length(value).units == u.m
    assert as_length(value).magnitude == 0


@pytest.mark.parametrize("value", [-2, 0, 3.5])
def test_length_context_and_explicit_units(value: float) -> None:
    """Apply context only to bare values and retain authored quantities."""
    assert as_length(value, default_unit=u.cm).to(u.mm).magnitude == pytest.approx(value * 10)
    explicit = value * u.inch
    assert as_length(explicit, default_unit=u.mm) is explicit


@pytest.mark.parametrize("value", [1, -1, "1 mm", None, object(), 1 * u.s, 1 * u.kg])
def test_invalid_lengths(value: object) -> None:
    """Reject ambiguous numbers, unsupported types, and incompatible dimensions."""
    with pytest.raises(InvalidGeometryError):
        as_length(value)


@pytest.mark.parametrize("point", [(), (0, 0, 0, 0)])
def test_invalid_point_dimensions(point: tuple[object, ...]) -> None:
    """Reject points outside the supported embedding dimensions."""
    with pytest.raises(InvalidGeometryError, match="one, two, or three"):
        as_point(point)


@pytest.mark.parametrize("dimension", [1, 2, 3])
def test_point_units(dimension: int) -> None:
    """Resolve every coordinate in a supported embedding dimension."""
    point = as_point((2,) * dimension, default_unit=u.mm)
    assert len(point) == dimension
    assert all(item.to(u.mm).magnitude == pytest.approx(2) for item in point)


@pytest.mark.parametrize(("value", "degrees"), [(90, 90), (-45, -45), (pi * u.rad, 180)])
def test_angles(value: object, degrees: float) -> None:
    """Convert radians while interpreting bare angles as degrees."""
    assert as_angle(value).to(u.degree).magnitude == pytest.approx(degrees)


@pytest.mark.parametrize("value", [None, "90", 1 * u.mm, 1 * u.s])
def test_invalid_angles(value: object) -> None:
    """Reject unsupported types and dimensional quantities."""
    with pytest.raises(InvalidGeometryError, match="angle"):
        as_angle(value)


@pytest.mark.parametrize(("value", "expected"), [(2, 2), (0.25, 0.25), (50 * u.percent, 0.5)])
def test_scale_factors(value: object, expected: float) -> None:
    """Resolve positive numeric and dimensionless quantity factors."""
    assert as_factor(value) == pytest.approx(expected)


@pytest.mark.parametrize("value", [0, -1, 0 * u.dimensionless, 1 * u.mm, "2", None])
def test_invalid_factors(value: object) -> None:
    """Reject non-positive, dimensional, and non-numeric factors."""
    with pytest.raises(InvalidGeometryError):
        as_factor(value)
