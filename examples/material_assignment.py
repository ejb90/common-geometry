"""Define a unit-aware material and assign it to geometry by stable ID."""

from common_geometry import Box
from common_geometry import units as u
from common_geometry.materials import (
    MaterialDefinition,
    MaterialState,
    MechanicalProperties,
    ModellingReference,
    ThermalProperties,
)

aluminium_6061_t6 = MaterialDefinition(
    id="material:aluminium-6061-t6",
    name="Aluminium 6061-T6",
    density=2.70 * u.g / u.cm**3,
    reference_state=MaterialState(temperature=293.15 * u.K, pressure=101325 * u.Pa),
    state="solid",
    mechanical=MechanicalProperties(
        elastic_modulus=68.9 * u.GPa,
        poisson_ratio=0.33 * u.dimensionless,
    ),
    thermal=ThermalProperties(conductivity=167 * u.watt / (u.metre * u.kelvin)),
    modelling=(
        ModellingReference(
            code="project-solver",
            name="Al6061_T6",
            library="project-materials",
            library_version="2026-01",
            model="linear-elastic-isotropic",
        ),
    ),
    source_uri="https://example.org/materials/aluminium-6061-t6",
    source_version="2026-01",
)

bracket = Box(
    length=80,
    width=40,
    height=8,
    units=u.mm,
    id="bracket",
    metadata={
        "material_id": aluminium_6061_t6.id,
        "manufacturing:process": "CNC milling",
    },
)

density = aluminium_6061_t6.resolved_density
if density is not None:
    density = density.to(u.kg / u.m**3)
print(f"Geometry material: {bracket.metadata['material_id']}")
print(f"Density:           {density:.0f}")
print(f"Property source:   {aluminium_6061_t6.source_uri}")
print(f"Source version:    {aluminium_6061_t6.source_version}")
