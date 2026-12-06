"""Describe an illustrative elemental blend using mass fractions."""

import json

from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

material = MaterialDefinition(
    id="material:fe-cr-example",
    name="Illustrative Fe-Cr blend",
    composition=Composition(
        basis="mass",
        components=(
            CompositionComponent(name="Fe", kind="element", fraction=0.8),
            CompositionComponent(name="Cr", kind="element", fraction=0.2),
        ),
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
