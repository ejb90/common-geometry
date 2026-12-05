"""Serializable coordinate-system declarations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from common_geometry.parameters.units import Quantity, units


class CoordinateChart(StrEnum):
    """Initially declared authoring charts."""

    X = "x"
    XY = "xy"
    XYZ = "xyz"
    R_THETA = "r-theta"
    RZ = "rz"
    R_THETA_Z = "r-theta-z"
    R_THETA_PHI = "r-theta-phi"


@dataclass(frozen=True, slots=True)
class Frame:
    """A named right-handed frame; complete basis transforms are staged."""

    id: str
    chart: CoordinateChart = CoordinateChart.XYZ
    origin: tuple[Quantity, Quantity, Quantity] = (
        0 * units.metre,
        0 * units.metre,
        0 * units.metre,
    )
