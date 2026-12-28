"""Build every example in a CAD program and keep what came out of it."""

import json
import shutil
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends import BACKENDS
from cbf.errors import CbfError
from cbf.forge import Forge
from tools.areas import Area
from tools.gallery.page import DESIGN_ENDINGS


def run(area: Area, output: Path, programs: list[str], word: str = "") -> int:
    """Build the examples with word in their folder or name, and count them.

    Every example gets the same folder as in examples/, with the model tree and a
    folder for each program.
    """
    if output.exists():
        shutil.rmtree(output)
    count = 0
    for path in sorted(area.examples.rglob("*.py")):
        place = path.relative_to(area.examples).with_suffix("")
        if word not in place.as_posix():
            continue
        model = Forge().load_model(path)
        _write(output / place / "model.json", tree(model))
        for program in programs:
            _build(model, program, output / place / program)
            count += 1
    return count


def tree(node: ir.Node) -> dict[str, Any]:
    """Return a model tree as plain data, without the lines of the model file."""
    values = {item.name: getattr(node, item.name) for item in fields(node) if item.repr}
    return {
        "type": type(node).__name__,
        **{
            name: tree(value) if isinstance(value, ir.Node) else value
            for name, value in values.items()
        },
    }


def _build(model: ir.Node, program: str, folder: Path) -> None:
    """Write everything that one program makes of a model.

    A refusal is part of the result, so that the page can show it.
    """
    backend = BACKENDS[program]()
    commands, solids, problem = [], [], ""
    try:
        commands = [
            {"name": command.name, "params": command.params}
            for command in backend.translate(model)
        ]
        with Forge(backend) as forge:
            forge.build(model)
            solids = [asdict(solid) for solid in forge.measure()]
            name = folder.parent.name
            forge.save(folder / f"{name}{DESIGN_ENDINGS[program]}")
            forge.save(folder / f"{name}.step")
            (folder / "picture.png").write_bytes(forge.picture())
    except CbfError as error:
        problem = str(error)
    _write(folder / "commands.json", commands)
    _write(folder / "measurements.json", {"problem": problem, "solids": solids})


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
