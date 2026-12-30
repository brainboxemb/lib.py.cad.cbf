"""Run a model file, and the model files that it imports.

---
architecture: [ARCH-IMPORT-01]
"""

import builtins
import os
import sys
from collections.abc import Callable, Iterable, Iterator
from functools import cached_property, partial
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

    def __init__(self, model_path: Iterable[Path], read: Read) -> None:
        self._model_path = model_path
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
        path = None if level else self._find(importer, name)
        if path is None:
            return builtins.__import__(name, globals, locals, fromlist, level)
        return self._modules.get(path) or self._run(path, name, self._read(path))

    def _find(self, importer: Path, name: str) -> Path | None:
        """Find a model file beside the importer, or else in the model path."""
        if name == "cbf":
            return None
        beside = importer.with_name(f"{name}.py")
        if beside != importer and beside.is_file():
            return beside
        if name in sys.stdlib_module_names:
            return None
        for known in self._known:
            found = [path for path in known.get(name, ()) if path != importer]
            if found:
                return _only(name, found)
        return None

    @cached_property
    def _known(self) -> list[dict[str, list[Path]]]:
        """The files by name, for each folder of the model path in its order.

        A load looks for them only once.
        """
        return [_by_name(folder) for folder in self._model_path]


def _only(name: str, found: list[Path]) -> Path:
    """Return the one file, or refuse to choose between files in the same folder."""
    if len(found) > 1:
        both = " and ".join(str(path) for path in found)
        message = f"import {name} can mean {both}. Rename one of them."
        raise InvalidModelError(message)
    return found[0]


def _by_name(folder: Path) -> dict[str, list[Path]]:
    known: dict[str, list[Path]] = {}
    for name, path in _models_in(folder):
        known.setdefault(name, []).append(path)
    return known


def _models_in(folder: Path) -> Iterator[tuple[str, Path]]:
    """Return every Python file in a folder and the folders in it, with its name.

    Folders of Git, Python and other tools are left out.
    """
    for place, folders, files in os.walk(folder):
        here = Path(place)
        folders[:] = sorted(
            name
            for name in folders
            if name[0] not in "._" and not (here / name / "pyvenv.cfg").exists()
        )
        for file in sorted(files):
            if file.endswith(".py"):
                yield file.removesuffix(".py"), here / file
