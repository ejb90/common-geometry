"""Normalize relative isotope amounts or percentages into atom fractions."""

import json

from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

material = MaterialDefinition(
    id="material:relative-isotope-amounts",
    composition=Composition.from_amounts(
        basis="atom",
        components=(
            CompositionAmount(name="B-10", kind="isotope", amount=80),
            CompositionAmount(name="B-11", kind="isotope", amount=20),
        ),
    ),
)

# The relative amounts export as atom fractions 0.8 and 0.2.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
