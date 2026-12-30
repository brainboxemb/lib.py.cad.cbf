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
from cbf.frontend.parameters.parameter import IMPORTED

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
        return vars(self._run(path, "cbf_model", source, {}))

    def names(self) -> set[str]:
        """Return the files that ran, as Python names them in a traceback."""
        return {str(module.__file__) for module in self._modules.values()}

    def _run(
        self, path: Path, name: str, source: bytes, mark: dict[str, bool]
    ) -> ModuleType:
        """Run one file. A mark tells its parameters that another file imports it."""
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
            return builtins.__import__(name, globals, locals, fromlist, level)
        return self._modules.get(path) or self._run(
            path, name, self._read(path), {IMPORTED: True}
        )

    def _find(self, importer: Path, name: str) -> Path | None:
        """Find a model file beside the importer, or else in the model path."""
        if name == "cbf":
            return None
        beside = importer.with_name(f"{name}.py")
        if beside != importer and beside.is_file():
            return beside
        if name in sys.stdlib_module_names:
            return None
        found = [path for path in self._known.get(name, ()) if path != importer]
        if len(found) > 1:
            both = " and ".join(str(path) for path in found)
            message = f"import {name} can mean {both}. Rename one of them."
            raise InvalidModelError(message)
        return found[0] if found else None

    @cached_property
    def _known(self) -> dict[str, list[Path]]:
        """The files in the model path by name. A load looks for them only once."""
        known: dict[str, list[Path]] = {}
        for folder in self._model_path:
            for name, path in _models_in(folder):
                paths = known.setdefault(name, [])
                if path not in paths:
                    paths.append(path)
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
