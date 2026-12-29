"""Run a model file and return the model tree that it describes.

---
architecture: [ARCH-MODEL-01]
"""

import traceback
from pathlib import Path
from typing import Any

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.solid import Solid


def load(path: Path) -> ir.Node:
    """Return the tree of the shape that the file names `model`.

    The file is ordinary Python and runs with your rights, so only load files
    that you trust.

    ---
    rules: [LOAD-01, LOAD-02]
    architecture: [ARCH-MODEL-01]
    """
    try:
        source = path.read_bytes()
    except OSError as error:
        raise InvalidModelError(f"Cannot read {path}: {error.strerror}.") from error
    names: dict[str, Any] = {"__name__": "cbf_model", "__file__": str(path)}
    try:
        exec(compile(source, str(path), "exec"), names)
    except Exception as error:
        reason = error.msg if isinstance(error, SyntaxError) else error
        raise InvalidModelError(f"{_place(path, error)}: {reason}") from error
    if "model" not in names:
        raise InvalidModelError(f"{path.name}: name the final shape `model`.")
    model = names["model"]
    if not isinstance(model, Solid):
        kind = type(model).__name__
        raise InvalidModelError(f"{path.name}: `model` must be a solid, not {kind}.")
    return model.node


def _place(path: Path, error: Exception) -> str:
    """Name the last line of the model file that led to the error."""
    if isinstance(error, SyntaxError) and error.filename == str(path):
        return f"{path.name}, line {error.lineno}"
    lines = [
        frame.lineno
        for frame in traceback.extract_tb(error.__traceback__)
        if frame.filename == str(path)
    ]
    return f"{path.name}, line {lines[-1]}" if lines else path.name
