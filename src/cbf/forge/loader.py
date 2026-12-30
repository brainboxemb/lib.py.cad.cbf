"""Run a model file and return the model tree that it describes.

---
architecture: [ARCH-MODEL-01]
"""

import traceback
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.forge.files import ModelFiles, Read
from cbf.frontend.component import Component
from cbf.frontend.parameters import Configurations
from cbf.frontend.solid import Solid


def load(
    path: Path, model_path: Iterable[Path] = (), read: Read = Path.read_bytes
) -> ir.Node:
    """Return the tree of the shape that the file names `model`.

    The file is ordinary Python and runs with your rights, so only load files
    that you trust. What it imports can be in `model_path`. An editor can give its
    own `read`, for text that is not saved yet.

    ---
    rules: [LOAD-01, LOAD-02, LOAD-03, LOAD-04]
    architecture: [ARCH-MODEL-01, ARCH-IMPORT-01]
    """
    try:
        source = read(path)
    except OSError as error:
        raise InvalidModelError(f"Cannot read {path}: {error.strerror}.") from error

    def run(changes: dict[tuple[int, int], float]) -> dict[str, Any]:
        return _run(path, source, ModelFiles(model_path, read), changes)

    names = run({})
    model = names["model"]
    if isinstance(model, Configurations):
        return _each(path, model, run)
    return _tree(path, model)


def _run(
    path: Path, source: bytes, files: ModelFiles, changes: dict[tuple[int, int], float]
) -> dict[str, Any]:
    """Run the file, and return the names in it. One of them is `model`."""
    try:
        names = files.run(path, source, changes)
    except Exception as error:
        reason = error.msg if isinstance(error, SyntaxError) else error
        place = _place(path, error, files.names())
        raise InvalidModelError(f"{place}: {reason}") from error
    if "model" not in names:
        raise InvalidModelError(f"{path.name}: name the final shape `model`.")
    for name, value in names.items():
        if isinstance(value, Configurations) and value is not names["model"]:
            raise InvalidModelError(
                f"{path.name}: {name} has configurations that nothing uses. Give the "
                "name `model` to the Configurations."
            )
    return names


def _tree(path: Path, model: object) -> ir.Node:
    """Return the tree of what the file names `model`."""
    if not isinstance(model, Solid | Component):
        kind = type(model).__name__
        hint = f" Put @component above class {kind}." if hasattr(model, "build") else ""
        raise InvalidModelError(
            f"{path.name}: `model` must be a solid or a component, not {kind}.{hint}"
        )
    try:
        return model.node
    except InvalidModelError as error:
        raise InvalidModelError(f"{path.name}: {error}") from error


def _each(
    path: Path,
    model: Configurations,
    run: Callable[[dict[tuple[int, int], float]], dict[str, Any]],
) -> ir.Configurations:
    """Run the file again for every configuration, with the values of that one.

    ---
    rules: [CONFIGURATION-03]
    architecture: [ARCH-CONFIGURATION-01]
    """
    rows = {}
    for row in model.rows:
        try:
            made = run(model.changes(row))["model"]
            made.refuse_other_values(row)
            tree = _tree(path, made.model)
        except InvalidModelError as error:
            message = f"In configuration {row.name!r}: {error}"
            raise InvalidModelError(message) from error
        parameters = tuple(one.named for one in made.parameters.values())
        rows[row.name] = ir.Configuration(row.name, tree, parameters, tuple(row.values))
    return ir.Configurations(tuple(rows.values()), rows[model.active.name], model.line)


def _place(path: Path, error: Exception, files: set[str]) -> str:
    """Name the last line of the model file that led to the error.

    When the mistake is in a file that it imports, name the line there too.
    """
    lines = [
        (frame.filename, frame.lineno)
        for frame in traceback.extract_tb(error.__traceback__)
        if frame.filename in files
    ]
    if isinstance(error, SyntaxError) and error.filename in files:
        lines.append((error.filename, error.lineno))
    own = [number for file, number in lines if file == str(path)]
    place = f"{path.name}, line {own[-1]}" if own else path.name
    if lines and lines[-1][0] != str(path):
        file, number = lines[-1]
        place += f": {Path(file).name}, line {number}"
    return place
