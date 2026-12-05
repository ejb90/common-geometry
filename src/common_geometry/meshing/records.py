"""Portable mesh controls kept separate from geometry definitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    from common_geometry.model import AssemblyDefinition, Definition
    from common_geometry.parameters.units import Quantity


@dataclass(frozen=True, slots=True)
class MeshSpecification:
    """Portable meshing controls kept separate from geometry recipes."""

    global_size: Quantity | None = None
    region_ids: tuple[str, ...] = ()
    interface_ids: tuple[str, ...] = ()
    conformal: bool = True


@dataclass(frozen=True, slots=True)
class MeshArtifact:
    """A mesh file and its semantic-to-native entity correspondence."""

    path: Path
    semantic_entities: dict[str, tuple[int, ...]]


class Mesher(Protocol):
    """Protocol implemented by optional meshing adapters."""

    name: str

    def mesh(
        self, model: Definition | AssemblyDefinition, specification: MeshSpecification
    ) -> MeshArtifact:
        """Generate a mesh from a portable model and explicit controls.

        Args:
            model: Root geometry or assembly definition.
            specification: Region, interface, size, and conformity controls.

        Returns:
            A mesh artifact with semantic entity mappings.

        Raises:
            UnsupportedCapabilityError: If the adapter cannot satisfy the specification.
            BackendEvaluationError: If the meshing engine fails.
        """
        ...
