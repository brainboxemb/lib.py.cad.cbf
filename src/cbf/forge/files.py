"""Run a model file, and the model files that it imports.

---
architecture: [ARCH-IMPORT-01]
"""

import builtins
from collections.abc import Iterable
from functools import partial
from pathlib import Path
from types import ModuleType
from typing import Any

from cbf.forge.finder import Finder, Read
from cbf.forge.project import advice
from cbf.frontend.parameters.parameter import CHANGES, IMPORTED, Changes


class ModelFiles:
    """The model files of one load. Each runs once, also when two files import it.

    ---
    rules: [LOAD-03, LOAD-04]
    architecture: [ARCH-IMPORT-01]
    """

    def __init__(self, model_path: Iterable[Path], read: Read) -> None:
        self._finder = Finder(model_path, read)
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
        path = None if level else self._finder.find(importer, name)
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
