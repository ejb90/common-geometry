"""Evaluate the multi-file model when run as a Python module."""

from common_geometry.backends import Build123dBackend
from examples.multi_file_assembly.model import model


def main() -> None:
    """Build the CAD result and print the complete occurrence paths."""
    result = Build123dBackend().evaluate(model)
    print(f"Native solids: {len(result.native.solids())}")
    for occurrence in model.occurrences():
        print(occurrence.path.location_tag)


if __name__ == "__main__":
    main()
