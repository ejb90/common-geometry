"""Declare a volume-basis mixture without assuming volume additivity or density."""

import json

from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

material = MaterialDefinition(
    id="material:compound-volume-example",
    composition=Composition(
        basis="volume",
        components=(
            CompositionComponent(name="H2O", kind="compound", fraction=0.75),
            CompositionComponent(name="C2H6O", kind="compound", fraction=0.25),
        ),
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
