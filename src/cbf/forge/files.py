"""Run a model file, and the model files that it imports.

---
architecture: [ARCH-IMPORT-01]
"""

import builtins
from collections.abc import Callable
from functools import partial
from pathlib import Path
from types import ModuleType
from typing import Any

from cbf.errors import InvalidModelError

Read = Callable[[Path], bytes]


class ModelFiles:
    """The model files of one load. Each runs once, also when two files import it.

    ---
    rules: [LOAD-03, LOAD-04]
    architecture: [ARCH-IMPORT-01]
    """

    def __init__(self, read: Read) -> None:
        self._read = read
        self._modules: dict[Path, ModuleType] = {}

    def run(self, path: Path, source: bytes) -> dict[str, Any]:
        """Run the file of the model itself, and return the names in it."""
        return vars(self._run(path, "cbf_model", source))

    def names(self) -> set[str]:
        """Return the files that ran, as Python names them in a traceback."""
        return {str(module.__file__) for module in self._modules.values()}

    def _run(self, path: Path, name: str, source: bytes) -> ModuleType:
        module = ModuleType(name)
        module.__file__ = str(path)
        # Python calls this function for every import in the file, and in no other file.
        own = {"__import__": partial(self._import, path.resolve())}
        vars(module)["__builtins__"] = vars(builtins) | own
        # Before it runs, so that two files that import each other do not go on forever.
        self._modules[path.resolve()] = module
        exec(compile(source, str(path), "exec"), vars(module))
        return module

    def _import(
        self,
        importer: Path,
        name: str,
        globals: Any = None,
        locals: Any = None,
        fromlist: Any = (),
        level: int = 0,
    ) -> ModuleType:
        path = None if level else _find(importer, name)
        if path is None:
            return builtins.__import__(name, globals, locals, fromlist, level)
        return self._modules.get(path) or self._run(path, name, self._read(path))


def _find(importer: Path, name: str) -> Path | None:
    """Find a model file next to the importer, or in the folder above it."""
    if name == "cbf" or not name.isidentifier():
        return None
    here = importer.parent
    places = [
        place.resolve()
        for folder in dict.fromkeys((here, here.parent))
        for place in (folder / f"{name}.py", folder / name / "model.py")
        if place.is_file()
    ]
    found = [place for place in dict.fromkeys(places) if place != importer]
    if len(found) > 1:
        both = " and ".join(str(place) for place in found)
        raise InvalidModelError(f"import {name} can mean {both}. Rename one of them.")
    return found[0] if found else None
