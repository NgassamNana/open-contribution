"""Unit tests for UI module initialization and CLI components."""

from scripts.ui import CLIInterface


def test_cli_interface_init():
    ui = CLIInterface()
    assert ui.console is not None
