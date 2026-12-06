"""Contracts implemented by CAD backends without leaking native handles into recipes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from collections.abc import Mapping

    from common_geometry.model import AssemblyDefinition, Definition
    from common_geometry.parameters.units import Quantity


@dataclass(frozen=True, slots=True)
class BackendCapabilities:
    """Declared adapter support; absence must never trigger a silent approximation."""

    operations: frozenset[str]
    embedding_dimensions: frozenset[int] = frozenset({3})
    supports_topology_history: bool = False


@dataclass(frozen=True, slots=True)
class EvaluatedObject:
    """Measured leaf occurrence, excluding assembly groups and construction operands.

    ``volume`` and ``surface_area`` are unknown for objects without solids. Positions
    describe the occurrence origin, not its centre of mass. All measurements carry units.
    ``tag`` is the local occurrence tag, and ``tag_hierarchy`` contains the root identifier
    followed by every occurrence tag. A standalone part uses its definition ID for both.
    """

    path: str
    tag: str
    tag_hierarchy: tuple[str, ...]
    parent_path: str | None
    depth: int
    definition_id: str
    occurrence_id: str | None
    operation: str
    position: tuple[Quantity, ...]
    metadata: Mapping[str, Any]
    volume: Quantity | None
    surface_area: Quantity | None


@dataclass(frozen=True, slots=True)
class EvaluatedResult:
    """Native output plus portable lineage, measured leaf objects, and diagnostics.

    Backends supporting inventory reports set ``root_id`` and populate ``objects`` with
    one record per leaf occurrence. An empty tuple with a root ID is a measured empty
    assembly; a missing root ID means reporting data was not supplied.
    """

    native: Any
    topology: dict[str, tuple[Any, ...]] = field(default_factory=dict)
    diagnostics: tuple[str, ...] = ()
    provenance: dict[str, str] = field(default_factory=dict)
    root_id: str | None = None
    objects: tuple[EvaluatedObject, ...] = ()


class Backend(Protocol):
    """Protocol for explicit recipe evaluation."""

    name: str
    capabilities: BackendCapabilities

    def evaluate(self, model: Definition | AssemblyDefinition) -> EvaluatedResult:
        """Evaluate a portable model without mutating its recipe.

        Args:
            model: Root geometry or assembly definition.

        Returns:
            Native handles, topology correspondence, diagnostics, and provenance.

        Raises:
            UnsupportedCapabilityError: If the model requests an undeclared capability.
            BackendEvaluationError: If the native kernel fails during evaluation.
        """
        ...
