"""Declare baseline conditions used by material property data or an EOS."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MaterialState

material = MaterialDefinition(
    id="material:reference-example",
    density=None,
    reference_state=MaterialState(
        density=8000 * u.kg / u.m**3,
        temperature=300 * u.K,
        pressure=0 * u.Pa,
        specific_internal_energy=0 * u.J / u.kg,
        compression=0 * u.dimensionless,
        compression_convention="rho/rho_ref - 1",
    ),
    initial_state=None,
)

# Reference density alone does not supply nominal density for mass reports.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
