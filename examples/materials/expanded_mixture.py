"""Expand measured mixed ingredients while preserving explicit boron enrichment."""

import json
from dataclasses import replace

from common_geometry import units as u
from common_geometry.materials import (
    Composition,
    CompositionAmount,
    MaterialDefinition,
    expand_elementals,
    expand_isotopics,
)

boron = Composition.from_amounts(
    basis="atom",
    components=(CompositionAmount("B-10", "isotope", 80), CompositionAmount("B-11", "isotope", 20)),
)
recipe = Composition.from_amounts(
    basis="mass",
    components=(
        CompositionAmount("B", "element", 10 * u.g, composition=boron),
        CompositionAmount("C-12", "isotope", 20 * u.g),
        CompositionAmount("H2O", "compound", 70 * u.g),
    ),
)
material = MaterialDefinition(id="material:expanded-mixture", composition=recipe)

# Boron retains its 80:20 atom enrichment; water uses natural H and O abundances.
print(
    json.dumps(
        {
            "authored": material.to_dict(),
            "elementals": replace(
                material, composition=expand_elementals(recipe, basis="mass")
            ).to_dict(),
            "isotopics": replace(
                material, composition=expand_isotopics(recipe, basis="mass")
            ).to_dict(),
        },
        indent=2,
        allow_nan=False,
    )
)
