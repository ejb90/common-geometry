"""CLI parsing, help, version, and staged-command failure behavior."""

from __future__ import annotations

import sys

import pytest

from common_geometry import __version__
from common_geometry.cli import main
from common_geometry.cli.main import build_parser

_USAGE_ERROR = 2


@pytest.mark.parametrize("command", ["validate", "inspect", "build", "export"])
def test_command_parser(command: str) -> None:
    """Parse every advertised command and preserve manifest paths containing spaces."""
    arguments = build_parser().parse_args([command, "a folder/model.json"])
    assert arguments.command == command
    assert arguments.manifest == "a folder/model.json"


@pytest.mark.parametrize("arguments", [["unknown"], ["build"], ["--unknown"]])
def test_parser_errors(arguments: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    """Return argparse's usage error for invalid or incomplete invocations."""
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args(arguments)
    assert error.value.code == _USAGE_ERROR
    assert "usage:" in capsys.readouterr().err


def test_main_without_command(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Show help and return success for a bare invocation."""
    monkeypatch.setattr(sys, "argv", ["common-geometry"])
    assert main() == 0
    assert "validate" in capsys.readouterr().out


@pytest.mark.parametrize(("flag", "expected"), [("--help", "usage:"), ("--version", __version__)])
def test_informational_flags(
    flag: str, expected: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exit successfully after displaying help or the package version."""
    monkeypatch.setattr(sys, "argv", ["common-geometry", flag])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 0
    assert expected in capsys.readouterr().out


@pytest.mark.parametrize("command", ["validate", "inspect", "build", "export"])
def test_staged_commands_fail_explicitly(
    command: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Never report success for workflows that have not been implemented."""
    monkeypatch.setattr(sys, "argv", ["common-geometry", command, "model.json"])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == _USAGE_ERROR
    assert f"the {command!r} workflow is not implemented" in capsys.readouterr().err
