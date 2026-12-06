"""Mix elements, isotopes, and compounds while retaining nested enrichment."""

import json

from common_geometry.materials import Composition, CompositionComponent, MaterialDefinition

boron_isotopics = Composition(
    basis="atom",
    components=(
        CompositionComponent(name="B-10", kind="isotope", fraction=0.8),
        CompositionComponent(name="B-11", kind="isotope", fraction=0.2),
    ),
)
material = MaterialDefinition(
    id="material:nested-mixture-example",
    composition=Composition(
        basis="mass",
        components=(
            CompositionComponent(
                name="B",
                kind="element",
                fraction=0.1,
                composition=boron_isotopics,
            ),
            CompositionComponent(name="C-12", kind="isotope", fraction=0.2),
            CompositionComponent(name="H2O", kind="compound", fraction=0.7),
        ),
    ),
)

print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
