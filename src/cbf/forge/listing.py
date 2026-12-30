"""List the files that a model uses, without running it.

---
architecture: [ARCH-IMPORT-01]
"""

import ast
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from importlib.util import find_spec
from pathlib import Path

from cbf.errors import InvalidModelError
from cbf.forge.finder import Finder, Read
from cbf.forge.project import FILE, advice


@dataclass(frozen=True)
class ListedImport:
    """One import of a model file, and the file that it means.

    ---
    api: [API-LISTED-IMPORT]
    """

    line: int
    name: str
    path: Path | None
    problem: str | None = None


@dataclass(frozen=True)
class ListedFile:
    """A file that a model uses, or the model itself.

    ---
    api: [API-LISTED-FILE]
    """

    path: Path
    project: Path | None
    imports: tuple[ListedImport, ...]
    problem: str | None = None


def list_files(
    path: Path, model_path: Iterable[Path] = (), read: Read = Path.read_bytes
) -> list[ListedFile]:
    """Return the model and every file that it uses, each once.

    This only reads the text. A mistake is part of the answer, so that the other files
    are still there. An editor can give its own `read`, as for a load.

    ---
    rules: [LIST-01, LIST-02]
    architecture: [ARCH-IMPORT-01]
    """
    listing = _Listing(model_path, read)
    listing.add(path.resolve())
    return list(listing.files.values())


class _Listing:
    """The files that are found so far."""

    def __init__(self, model_path: Iterable[Path], read: Read) -> None:
        self.files: dict[Path, ListedFile] = {}
        self._finder = Finder(model_path, read)
        self._read = read

    def add(self, path: Path) -> None:
        """Add a file, and then the files that it imports."""
        project = path.with_name(FILE)
        empty = ListedFile(path, project if project.is_file() else None, ())
        # Its place comes before those of its imports. And two files that import each
        # other do not go on forever.
        self.files[path] = empty
        try:
            written = _imports(path, self._read(path))
        except OSError as error:
            problem = f"Cannot read {path}: {error.strerror}."
            self.files[path] = replace(empty, problem=problem)
        except SyntaxError as error:
            problem = f"{path.name}, line {error.lineno}: {error.msg}"
            self.files[path] = replace(empty, problem=problem)
        else:
            imports = tuple(self._follow(path, written))
            self.files[path] = replace(empty, imports=imports)

    def _follow(
        self, importer: Path, written: list[tuple[int, str]]
    ) -> Iterator[ListedImport]:
        for line, name in written:
            found = self._look_up(importer, line, name)
            if found and found.path and found.path not in self.files:
                self.add(found.path)
            if found:
                yield found

    def _look_up(self, importer: Path, line: int, name: str) -> ListedImport | None:
        """Return the file that an import means. CBF and modules of Python have none."""
        if name.startswith("."):
            problem = "An import that starts with a dot finds no model file."
            return ListedImport(line, name, None, problem)
        try:
            path = self._finder.find(importer, name)
            if path:
                return ListedImport(line, name, path.resolve())
            if _is_module(name.partition(".")[0]):
                return None
            problem = advice(importer, name, self._read)
        except InvalidModelError as error:
            problem = str(error)
        return ListedImport(line, name, None, problem)


def _imports(path: Path, source: bytes) -> list[tuple[int, str]]:
    """Return the line and the name of every import, in the order of the text."""
    nodes = [
        node
        for node in ast.walk(ast.parse(source, str(path)))
        if isinstance(node, ast.Import | ast.ImportFrom)
    ]
    nodes.sort(key=lambda node: (node.lineno, node.col_offset))
    return [(node.lineno, name) for node in nodes for name in _names(node)]


def _names(node: ast.Import | ast.ImportFrom) -> list[str]:
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    return ["." * node.level + (node.module or "")]


def _is_module(name: str) -> bool:
    """Whether Python itself has this module. This looks for it, and does not run it."""
    if name == "cbf" or name in sys.stdlib_module_names:
        return True
    try:
        return find_spec(name) is not None
    except ValueError:  # a module that runs already, and that has no file
        return True
