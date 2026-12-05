"""Contracts implemented by CAD backends without leaking native handles into recipes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from common_geometry.model import AssemblyDefinition, Definition


@dataclass(frozen=True, slots=True)
class BackendCapabilities:
    """Declared adapter support; absence must never trigger a silent approximation."""

    operations: frozenset[str]
    embedding_dimensions: frozenset[int] = frozenset({3})
    supports_topology_history: bool = False


@dataclass(frozen=True, slots=True)
class EvaluatedResult:
    """Native output plus portable lineage and diagnostics."""

    native: Any
    topology: dict[str, tuple[Any, ...]] = field(default_factory=dict)
    diagnostics: tuple[str, ...] = ()
    provenance: dict[str, str] = field(default_factory=dict)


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
