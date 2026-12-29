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
MODELS = {
    path.stem: path.read_text("utf-8")
    for path in sorted((ROOT / "examples").rglob("*.py"))
}
MODELS |= {
    f"api {path.stem}": example
    for path in sorted((ROOT / "api").rglob("*.yml"))
    if path.parent.name != "forge"
    for example in [yaml.safe_load(path.read_text("utf-8"))["example"]]
}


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
    path = tmp_path / "model.py"
    path.write_text(MODELS[name], encoding="utf-8")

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
