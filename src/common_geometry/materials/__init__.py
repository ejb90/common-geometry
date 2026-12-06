"""Portable material definitions and catalogue adapter boundaries."""

from common_geometry.materials.chemistry import expand_elementals, expand_isotopics
from common_geometry.materials.records import (
    Composition,
    CompositionAmount,
    CompositionComponent,
    MaterialDefinition,
    MaterialState,
    MechanicalProperties,
    ModellingReference,
    ThermalProperties,
)

__all__ = [
    "Composition",
    "CompositionAmount",
    "CompositionComponent",
    "MaterialDefinition",
    "MaterialState",
    "MechanicalProperties",
    "ModellingReference",
    "ThermalProperties",
    "expand_elementals",
    "expand_isotopics",
]
