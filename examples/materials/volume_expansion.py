"""Expand a volume recipe using explicit constituent densities."""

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

recipe = Composition.from_amounts(
    basis="volume",
    components=(
        CompositionAmount("H2O", "compound", 50 * u.ml, density=1 * u.g / u.cm**3),
        CompositionAmount("C2H6O", "compound", 50 * u.ml, density=0.8 * u.g / u.cm**3),
    ),
)
material = MaterialDefinition(id="material:volume-expansion", composition=recipe)

# These illustrative densities give 50 g water and 40 g ethanol for expansion.
# They do not imply a bulk mixture density or volume-additivity assumption.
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
