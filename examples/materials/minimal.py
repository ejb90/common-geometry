"""Declare only a material identity, leaving physical values unspecified."""

import json

from common_geometry.materials import MaterialDefinition

material = MaterialDefinition(id="material:unspecified", name="Unspecified material")

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
