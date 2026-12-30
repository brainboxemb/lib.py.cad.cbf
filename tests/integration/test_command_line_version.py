"""The command line shows which CBF is installed.

---
architecture: [ARCH-MODEL-01]
"""

import sys
from importlib.metadata import version

import pytest

from cbf import __main__ as command_line


def test_the_command_line_shows_the_version(monkeypatch, capsys):
    """Asks which CBF this is, without a model file.

    ---
    given: the argument --version
    expect: the version of the installed CBF, and no error
    """
    monkeypatch.setattr(sys, "argv", ["cbf", "--version"])

    with pytest.raises(SystemExit) as end:
        command_line.main()

    assert end.value.code == 0
    assert capsys.readouterr().out == f"CBF {version('cbf')}\n"
