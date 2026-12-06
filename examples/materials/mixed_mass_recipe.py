"""Normalize weighed elements, isotopes, and compounds with nested isotopics."""

import json

from common_geometry import units as u
from common_geometry.materials import Composition, CompositionAmount, MaterialDefinition

boron_isotopics = Composition.from_amounts(
    basis="atom",
    components=(
        CompositionAmount(name="B-10", kind="isotope", amount=80),
        CompositionAmount(name="B-11", kind="isotope", amount=20),
    ),
)
material = MaterialDefinition(
    id="material:weighed-mixed-composition",
    composition=Composition.from_amounts(
        basis="mass",
        components=(
            CompositionAmount(
                name="B", kind="element", amount=10 * u.g, composition=boron_isotopics
            ),
            CompositionAmount(name="C-12", kind="isotope", amount=20 * u.g),
            CompositionAmount(name="H2O", kind="compound", amount=0.07 * u.kg),
        ),
    ),
)

# Bulk mass fractions are 0.1, 0.2, and 0.7; nested atom fractions remain 0.8 and 0.2.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
