"""Declare starting conditions independently of reference conditions."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MaterialState

material = MaterialDefinition(
    id="material:initial-example",
    # Choose this initial density explicitly for geometry mass reports.
    density=8800 * u.kg / u.m**3,
    initial_state=MaterialState(
        density=8800 * u.kg / u.m**3,
        temperature=400 * u.K,
        pressure=2 * u.GPa,
        specific_internal_energy=10 * u.kJ / u.kg,
        compression=None,
    ),
    reference_state=None,
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
