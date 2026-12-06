"""Declare specialized electrical properties through the extension mapping."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition

material = MaterialDefinition(
    id="material:electrical-example",
    properties={
        "electrical_conductivity": 1e6 * u.S / u.m,
        "relative_permittivity": None,
    },
)

# Extension names are authored keys; their physical dimensions are not inferred.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
