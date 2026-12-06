"""Leave values null and declare material identities in two external libraries."""

import json

from common_geometry import units as u
from common_geometry.materials import MaterialDefinition, MaterialState, ModellingReference

material = MaterialDefinition(
    id="material:library-backed",
    name="Library-backed solid",
    density=None,
    composition=None,
    mechanical=None,
    thermal=None,
    initial_state=MaterialState(temperature=300 * u.K, pressure=None),
    reference_state=None,
    properties={"electrical_conductivity": None},
    modelling=(
        ModellingReference(
            code="mechanical-solver",
            name="solid_elastic",
            library="project-mechanical-materials",
            library_version="rev-2",
            model="linear-elastic-isotropic",
        ),
        ModellingReference(
            code="thermal-solver",
            name="solid_thermal",
            library="project-thermal-materials",
            library_uri="urn:example:thermal-library",
            options={"interpolation": "linear"},
        ),
    ),
)

# This exports the references and nulls; it does not load either library.
print(json.dumps(material.to_dict(), indent=2, allow_nan=False))
