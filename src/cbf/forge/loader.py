"""Run a model file and return the model tree that it describes.

---
architecture: [ARCH-MODEL-01]
"""

import traceback
from collections.abc import Iterable
from pathlib import Path

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.forge.files import ModelFiles, Read
from cbf.frontend.component import Component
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
    files = ModelFiles(model_path, read)
    try:
        names = files.run(path, source)
    except Exception as error:
        reason = error.msg if isinstance(error, SyntaxError) else error
        place = _place(path, error, files.names())
        raise InvalidModelError(f"{place}: {reason}") from error
    if "model" not in names:
        raise InvalidModelError(f"{path.name}: name the final shape `model`.")
    model = names["model"]
    if not isinstance(model, Solid | Component):
        kind = type(model).__name__
        raise InvalidModelError(
            f"{path.name}: `model` must be a solid or a component, not {kind}."
        )
    try:
        return model.node
    except InvalidModelError as error:
        raise InvalidModelError(f"{path.name}: {error}") from error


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
