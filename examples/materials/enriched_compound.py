"""Expand a compound with nested elemental enrichment and explicit stoichiometry."""

import json
from dataclasses import replace

from common_geometry.materials import (
    Composition,
    CompositionAmount,
    CompositionComponent,
    MaterialDefinition,
    expand_elementals,
    expand_isotopics,
)

boron = Composition.from_amounts(
    basis="atom",
    components=(CompositionAmount("B-10", "isotope", 80), CompositionAmount("B-11", "isotope", 20)),
)
compound_contents = Composition.from_amounts(
    basis="atom",
    components=(
        CompositionAmount("B", "element", 4, composition=boron),
        CompositionAmount("C", "element", 1),
    ),
)
recipe = Composition(
    basis="mole",
    components=(CompositionComponent("B4C", "compound", 1, composition=compound_contents),),
)
material = MaterialDefinition(id="material:enriched-boron-carbide", composition=recipe)

# Four B atoms for each C atom; only B uses the supplied 80:20 enrichment.
print(
    json.dumps(
        {
            "authored": material.to_dict(),
            "elementals": replace(material, composition=expand_elementals(recipe)).to_dict(),
            "isotopics": replace(material, composition=expand_isotopics(recipe)).to_dict(),
        },
        indent=2,
        allow_nan=False,
    )
)
