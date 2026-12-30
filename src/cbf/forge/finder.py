"""Find the model file that an import means.

A run and a list of the files both ask this, so they never disagree.

---
architecture: [ARCH-IMPORT-01]
"""

import os
import sys
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

from cbf.errors import InvalidModelError
from cbf.forge.project import import_paths

Read = Callable[[Path], bytes]


class Finder:
    """Where the imports of one model are found.

    ---
    rules: [LOAD-03]
    architecture: [ARCH-IMPORT-01]
    """

    def __init__(self, model_path: Iterable[Path], read: Read) -> None:
        self._model_path = list(model_path)
        # A load looks in every folder only once.
        self._folders: dict[Path, dict[str, list[Path]]] = {}
        # The folder in which a file was found, for the files that came from one.
        self._found_in: dict[Path, Path] = {}
        self._read = read

    def find(self, importer: Path, name: str) -> Path | None:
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
