"""Describe an isotope-only composition using explicit atom fractions."""

import json

from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

material = MaterialDefinition(
    id="material:boron-isotopics-example",
    composition=Composition(
        basis="atom",
        components=(
            CompositionComponent(name="B-10", kind="isotope", fraction=0.8),
            CompositionComponent(name="B-11", kind="isotope", fraction=0.2),
        ),
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
