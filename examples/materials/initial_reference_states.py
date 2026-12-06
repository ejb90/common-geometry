"""Define independent starting and reference conditions with relative compression."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MaterialState

material = MaterialDefinition(
    id="material:relative-compression-example",
    # Deliberately use the initial density for geometry mass reports.
    density=8800 * u.kg / u.m**3,
    initial_state=MaterialState(
        density=8800 * u.kg / u.m**3,
        temperature=400 * u.K,
        pressure=2 * u.GPa,
        specific_internal_energy=10 * u.kJ / u.kg,
        compression=0.1 * u.dimensionless,
        compression_convention="rho/rho_ref - 1",
    ),
    reference_state=MaterialState(
        density=8000 * u.kg / u.m**3,
        temperature=300 * u.K,
        pressure=0 * u.Pa,
        specific_internal_energy=0 * u.J / u.kg,
        compression=0 * u.dimensionless,
        compression_convention="rho/rho_ref - 1",
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
