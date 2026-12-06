"""Express the same illustrative conditions with a density-ratio convention."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MaterialState

material = MaterialDefinition(
    id="material:density-ratio-example",
    # Nominal report density is an explicit choice, independent of either state.
    density=8800 * u.kg / u.m**3,
    initial_state=MaterialState(
        density=8800 * u.kg / u.m**3,
        temperature=400 * u.K,
        pressure=2 * u.GPa,
        specific_internal_energy=10 * u.kJ / u.kg,
        compression=1.1 * u.dimensionless,
        compression_convention="rho/rho_ref",
    ),
    reference_state=MaterialState(
        density=8000 * u.kg / u.m**3,
        temperature=300 * u.K,
        pressure=0 * u.Pa,
        specific_internal_energy=0 * u.J / u.kg,
        compression=1 * u.dimensionless,
        compression_convention="rho/rho_ref",
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
