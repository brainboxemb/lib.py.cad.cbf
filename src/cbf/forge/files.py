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
from cbf.forge.project import FILE, read_import_paths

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
            try:
                return builtins.__import__(name, globals, locals, fromlist, level)
            except ModuleNotFoundError as error:
                if level or error.name != name:
                    raise
                raise ModuleNotFoundError(self._advice(importer, name)) from None
        return self._modules.get(path) or self._run(path, name, self._read(path))

    def _find(self, importer: Path, name: str) -> Path | None:
        """Find a model file beside the importer, or else where its project says."""
        if name == "cbf":
            return None
        beside = importer.with_name(f"{name}.py")
        if beside != importer and beside.is_file():
            return beside
        if name in sys.stdlib_module_names:
            return None
        for folder in self._import_paths(importer) + self._model_path:
            known = self._known(folder).get(name, ())
            found = [path for path in known if path != importer]
            if found:
                return _only(name, found)
        return None

    def _import_paths(self, importer: Path) -> list[Path]:
        """Return the folders in the project beside a file. Most files have none."""
        project = importer.with_name(FILE)
        if not project.is_file():
            return []
        try:
            text = self._read(project).decode("utf-8-sig")
        except (OSError, UnicodeDecodeError) as error:
            raise InvalidModelError(f"Cannot read {project}: {error}.") from error
        return [
            (importer.parent / folder).resolve() for folder in read_import_paths(text)
        ]

    def _advice(self, importer: Path, name: str) -> str:
        """Say what to do when an import is found nowhere."""
        folders = self._import_paths(importer)
        missing = [str(folder) for folder in folders if not folder.is_dir()]
        if missing:
            advice = f"{FILE} names a folder that is not there: {', '.join(missing)}"
        else:
            advice = f"If it is a model, name its folder in {FILE} beside this file"
        return f"No module named '{name}'. {advice}."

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
