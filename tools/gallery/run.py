"""Build every example in a CAD program and keep what came out of it.

---
architecture: [ARCH-OUT-01]
"""

import json
import shutil
from dataclasses import asdict, fields, is_dataclass
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.backends import BACKENDS, Backend
from cbf.errors import CbfError
from cbf.forge import Forge
from runner import batch
from runner.batch import Job, Result
from tools.areas import Area


def run(area: Area, output: Path, programs: list[str], word: str = "") -> int:
    """Build the examples with word in their folder or name, and count them.

    Every example gets the same folder as in examples/, with the model tree and a
    folder for each program.
    """
    if output.exists():
        shutil.rmtree(output)
    models = {}
    for path in sorted(area.examples.rglob("*.py")):
        place = path.relative_to(area.examples).with_suffix("")
        if word in place.as_posix():
            models[place] = Forge().load_model(path)
            _write(output / place / "model.json", tree(models[place]))
    for program in programs:
        backend = BACKENDS[program]()
        names = {
            place: (place.name + backend.design_ending, f"{place.name}.step")
            for place in models
        }
        jobs = [
            Job(model, picture=True, files=frozenset(names[place]))
            for place, model in models.items()
        ]
        results = batch.run(backend, jobs) if jobs else {}
        for place, model in models.items():
            result = results[model]
            _keep(
                result,
                _commands(backend, model),
                names[place],
                output / place / program,
            )
    return len(models) * len(programs)


def tree(value: Any) -> Any:
    """Return a model tree as plain data, without the lines of the model file."""
    if isinstance(value, tuple):
        return [tree(item) for item in value]
    if not is_dataclass(value):
        return value
    shown = {
        item.name: tree(getattr(value, item.name))
        for item in fields(value)
        if item.repr
    }
    return {"type": type(value).__name__, **shown}


def _commands(backend: Backend, model: ir.Node) -> list[dict[str, Any]]:
    try:
        commands = backend.translate(model)
    except CbfError:  # The result of the batch has the reason.
        return []
    return [{"name": command.name, "params": command.params} for command in commands]


def _keep(
    result: Result, commands: list[dict[str, Any]], names: tuple[str, ...], folder: Path
) -> None:
    """Write everything that one program made of a model.

    A refusal is part of the result, so that the page can show it.
    """
    solids = [asdict(solid) for solid in result.solids]
    _write(folder / "commands.json", commands)
    _write(folder / "measurements.json", {"problem": result.problem, "solids": solids})
    files = {"picture.png": result.picture}
    files |= {name: result.files.get(name, b"") for name in names}
    for name, data in files.items():
        if data:
            (folder / name).write_bytes(data)


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
