"""Backend-neutral selection declarations."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Cardinality(StrEnum):
    """Expected number of topology entities resolved by a semantic selection."""

    ONE = "one"
    ONE_OR_MORE = "one_or_more"
    ZERO_OR_MORE = "zero_or_more"


@dataclass(frozen=True, slots=True)
class SemanticSelection:
    """A semantic query that must be resolved and checked after evaluation."""

    id: str
    source_id: str
    expression: str
    expected: Cardinality = Cardinality.ONE
