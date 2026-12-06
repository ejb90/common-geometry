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
