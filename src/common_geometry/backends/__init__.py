"""Evaluation protocols and optional backend adapters."""

from common_geometry.backends.build123d import Build123dBackend
from common_geometry.backends.protocols import (
    Backend,
    BackendCapabilities,
    EvaluatedObject,
    EvaluatedResult,
)

__all__ = [
    "Backend",
    "BackendCapabilities",
    "Build123dBackend",
    "EvaluatedObject",
    "EvaluatedResult",
]
