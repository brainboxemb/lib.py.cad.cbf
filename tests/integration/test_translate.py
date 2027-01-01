"""Every example becomes commands for every CAD program, without starting one.

---
architecture: [ARCH-API-01, ARCH-PLAN-01]
"""

import json
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from cbf import NotSupportedError, ir
from cbf.backends import BACKENDS
from cbf.forge import Forge

ROOT = Path(__file__).parents[2]
MODELS = {path.stem: path for path in sorted((ROOT / "examples").rglob("*.py"))}
MODELS |= {
    f"api {path.stem}": example
    for path in sorted((ROOT / "api").rglob("*.yml"))
    if "forge" not in path.relative_to(ROOT).parts
    for example in [yaml.safe_load(path.read_text("utf-8"))["example"]]
}

MODELS["pattern that is joined"] = """
from cbf import Box, Linear

model = Box(1, 1, 1).pattern(Linear(3, x=2))
"""


def _file(name, folder):
    """Return an example itself, because it can import the file beside it."""
    if isinstance(MODELS[name], Path):
        return MODELS[name]
    path = folder / "model.py"
    path.write_text(MODELS[name], encoding="utf-8")
    return path


@pytest.mark.parametrize("backend", BACKENDS.values())
@pytest.mark.parametrize("name", MODELS)
def test_a_model_file_becomes_commands_that_are_plain_data(name, backend, tmp_path):
    """Checks that everything that we show in the examples and the API definitions can
    be translated for both CAD programs. No program is needed for this.

    ---
    given: >-
      load and translate every example in examples/ and api/, for both CAD programs.
    expect: at least one command, and all parameters can be written as JSON.
    """
    path = _file(name, tmp_path)

    commands = backend().translate(Forge().load_model(path))

    assert commands
    assert json.dumps([command.params for command in commands])


@pytest.mark.parametrize("backend", BACKENDS.values())
def test_unknown_node_is_refused_before_anything_is_built(backend):
    """Checks that a backend that meets something new says so, and does not leave that
    part out of the model.

    ---
    given: translate a cut with a kind of node that the backend does not know.
    expect: an error that names the node, and no commands.
    """

    @dataclass(frozen=True)
    class Unknown(ir.Node):
        pass

    with pytest.raises(NotSupportedError, match="Unknown"):
        backend().translate(ir.Cut(ir.Box(1, 1, 1), Unknown()))


@pytest.mark.parametrize("backend", BACKENDS.values())
@pytest.mark.parametrize("name", MODELS)
def test_every_command_knows_its_line(name, backend, tmp_path):
    """Checks that a refusal of a CAD program can always name the line in the model.
    A command without a line would leave the author searching.

    ---
    given: translate every example in examples/ and api/, for both CAD programs.
    expect: every command has a line of a model file, and not one of CBF itself.
    rules: [BUILD-05]
    architecture: [ARCH-ERROR-01]
    """
    path = _file(name, tmp_path)

    commands = backend().translate(Forge().load_model(path))

    files = {Path(command.source.file) for command in commands}
    assert all(file.is_file() for file in files)
    assert not any(file.is_relative_to(ROOT / "src") for file in files)
