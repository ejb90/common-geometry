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
