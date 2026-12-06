"""Expand a chemical formula into natural elemental and isotopic atom fractions."""

import json
from dataclasses import replace

from common_geometry.materials import (
    Composition,
    CompositionComponent,
    MaterialDefinition,
    expand_elementals,
    expand_isotopics,
)

recipe = Composition(basis="mole", components=(CompositionComponent("H2O", "compound", 1),))
material = MaterialDefinition(id="material:water-formula", composition=recipe)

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
