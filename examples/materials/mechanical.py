"""Supply optional isotropic mechanical data without requiring thermal data."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MechanicalProperties

material = MaterialDefinition(
    id="material:mechanical-example",
    mechanical=MechanicalProperties(
        elastic_modulus=200 * u.GPa,
        poisson_ratio=0.3 * u.dimensionless,
        shear_modulus=None,
        bulk_modulus=None,
        yield_strength=250 * u.MPa,
        ultimate_strength=None,
    ),
    thermal=None,
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
