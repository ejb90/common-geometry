"""Normalize the measured masses of ingredients after mixing."""

import json

from common_geometry import units as u
from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

material = MaterialDefinition(
    id="material:weighed-mixture",
    composition=Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount(name="Fe", kind="element", amount=25 * u.g),
            CompositionAmount(name="Cr", kind="element", amount=0.075 * u.kg),
        ),
    ),
)

# The 100 g recipe exports mass fractions 0.25 Fe and 0.75 Cr.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
