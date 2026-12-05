"""Small CLI shell for the staged validate/build/inspect/export commands."""

from __future__ import annotations

import argparse

from common_geometry import __version__


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level command-line parser.

    Returns:
        A parser containing the staged validate, inspect, build, and export commands.
    """
    parser = argparse.ArgumentParser(
        prog="common-geometry",
        description="Inspect and evaluate portable geometry recipes.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    subparsers = parser.add_subparsers(dest="command")
    for command in ("validate", "inspect", "build", "export"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("manifest", help="Path to a versioned recipe manifest")
    return parser


def main() -> int:
    """Run the command-line interface.

    Returns:
        Zero after displaying help. Unimplemented staged commands terminate through
        ``ArgumentParser.error`` with its standard non-zero status.
    """
    parser = build_parser()
    arguments = parser.parse_args()
    if arguments.command is None:
        parser.print_help()
        return 0
    return parser.error(f"the {arguments.command!r} workflow is not implemented in this skeleton")
