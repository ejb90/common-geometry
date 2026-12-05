"""Protocol for non-authoritative visualization."""

from typing import Protocol

from common_geometry.backends import EvaluatedResult


class Viewer(Protocol):
    """Protocol for displaying non-authoritative evaluated geometry."""

    name: str

    def show(self, result: EvaluatedResult) -> None:
        """Display an evaluated result.

        Args:
            result: Backend output to visualize without changing its recipe or semantics.
        """
        ...
