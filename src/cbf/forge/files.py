"""Run a model file, and the model files that it imports.

---
architecture: [ARCH-IMPORT-01]
"""

import builtins
import os
import sys
from collections.abc import Callable, Iterable, Iterator
from functools import partial
from pathlib import Path
from types import ModuleType
from typing import Any

from cbf.errors import InvalidModelError
from cbf.forge.project import advice, import_paths
from cbf.frontend.parameters.parameter import CHANGES, IMPORTED, Changes

Read = Callable[[Path], bytes]


class ModelFiles:
    """The model files of one load. Each runs once, also when two files import it.

    ---
    rules: [LOAD-03, LOAD-04]
    architecture: [ARCH-IMPORT-01]
    """

    def __init__(self, model_path: Iterable[Path], read: Read) -> None:
        self._model_path = list(model_path)
        # A load looks in every folder only once.
        self._folders: dict[Path, dict[str, list[Path]]] = {}
        # The folder in which a file was found, for the files that came from one.
        self._found_in: dict[Path, Path] = {}
        self._read = read
        self._modules: dict[Path, ModuleType] = {}

    def run(
        self,
        path: Path,
        source: bytes,
        changes: dict[tuple[int, int], float] | None = None,
    ) -> dict[str, Any]:
        """Run the file of the model itself, and return the names in it.

        A configuration gives some parameters another value than the file does.
        """
        mark = {CHANGES: Changes(changes or {})}
        return vars(self._run(path, "cbf_model", source, mark))

    def names(self) -> set[str]:
        """Return the files that ran, as Python names them in a traceback."""
        return {str(module.__file__) for module in self._modules.values()}

    def _run(
        self, path: Path, name: str, source: bytes, mark: dict[str, Any]
    ) -> ModuleType:
        """Run one file. The mark is for its parameters: what they have to know."""
        module = ModuleType(name)
        module.__file__ = str(path)
        # Python calls this function for every import in the file, and in no other file.
        own = {"__import__": partial(self._import, path.resolve())}
        vars(module)["__builtins__"] = vars(builtins) | own
        vars(module).update(mark)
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
            try:
                return builtins.__import__(name, globals, locals, fromlist, level)
            except ModuleNotFoundError as error:
                if level or error.name != name:
                    raise
                raise ModuleNotFoundError(advice(importer, name, self._read)) from None
        return self._modules.get(path) or self._run(
            path, name, self._read(path), {IMPORTED: True}
        )

    def _find(self, importer: Path, name: str) -> Path | None:
        """Find a model file beside the importer, or else where its project says."""
        if name == "cbf":
            return None
        beside = importer.with_name(f"{name}.py")
        if beside != importer and beside.is_file():
            if importer in self._found_in:
                self._found_in.setdefault(beside, self._found_in[importer])
            return beside
        if name in sys.stdlib_module_names:
            return None
        return self._find_elsewhere(importer, name)

    def _find_elsewhere(self, importer: Path, name: str) -> Path | None:
        # A model of the catalog finds the others there, whoever imports it.
        home = [self._found_in[importer]] if importer in self._found_in else []
        for folder in import_paths(importer, self._read) + home + self._model_path:
            known = self._known(folder).get(name, ())
            found = [path for path in known if path != importer]
            if found:
                path = _only(name, found)
                self._found_in.setdefault(path, folder)
                return path
        return None

    def _known(self, folder: Path) -> dict[str, list[Path]]:
        if folder not in self._folders:
            self._folders[folder] = _by_name(folder)
        return self._folders[folder]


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
