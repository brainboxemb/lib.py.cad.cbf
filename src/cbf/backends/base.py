"""What every backend offers."""

import shutil
import warnings
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar, Self

from cbf import ir
from cbf.backends.edges import Edge, Search, find
from cbf.errors import (
    BackendError,
    InvalidModelError,
    NotSupportedError,
    SeparatePiecesWarning,
)
from cbf.ir.values import Source, Vector


@dataclass(frozen=True)
class Command:
    """One command for a CAD program, as plain data."""

    name: str
    params: dict[str, Any]
    reason: str | None = field(default=None, compare=False)
    """Why this command is needed, when a shape could not be placed directly."""
    one_body: bool = field(default=False, compare=False)
    """Whether a later command uses the result, under the one name it has.

    A cut or an intersection can fall apart, and then only one piece keeps that name.
    So the backend joins the pieces to one body before it goes on.
    """
    source: Source | None = field(default=None, compare=False)
    """The line in the model, for a message about this command."""
    search: Search | None = field(default=None, compare=False)
    """For a fillet or a chamfer: `edges` holds names, and this finds the edges."""

    def find_edges(self, edges: list[Edge]) -> list[str | int]:
        """Return the keys of the edges that the model chose.

        ---
        rules: [EDGE-01, EDGE-05]
        architecture: [ARCH-EDGE-01]
        """
        try:
            return find(self.search, edges)
        except InvalidModelError as error:
            raise InvalidModelError(f"{self.place}{error}") from error

    @property
    def place(self) -> str:
        """The line in the model, to put before a message about chosen edges."""
        return f"{self.source}: " if self.search else ""

    def warn_about_pieces(self, count: int) -> None:
        """Tell the author that this command made a solid fall apart.

        ---
        rules: [BUILD-03]
        architecture: [ARCH-PIECES-01]
        """
        message = f"This solid fell apart into {count} separate pieces."
        file, line = self.source.file, self.source.line
        warnings.warn_explicit(message, SeparatePiecesWarning, file, line)


@dataclass(frozen=True)
class Measurement:
    """What the CAD program reports about one solid."""

    volume: float
    minimum: Vector
    maximum: Vector


PICTURE_SIZE = (800, 600)
NOTHING_LEFT = "Nothing is left of a solid that is used in another operation."


class Backend(ABC):
    """Translate a model and run the commands in one CAD program.

    Translating needs no CAD program. The other methods need a started one: use
    the backend in a with block, or let Forge do that.
    """

    design_ending: ClassVar[str]
    """The ending of the design files of this program."""

    @abstractmethod
    def translate(self, node: ir.Node) -> list[Command]:
        """Return the commands for a model, without starting a CAD program."""

    @abstractmethod
    def start(self) -> None:
        """Start the CAD program with an empty design."""

    @abstractmethod
    def stop(self) -> None:
        """Stop the CAD program."""

    @abstractmethod
    def clear(self) -> None:
        """Throw the design away and go on with an empty one."""

    @abstractmethod
    def send(self, commands: list[Command]) -> None:
        """Run the commands in order; raise BackendError when one fails."""

    @abstractmethod
    def measure(self) -> list[Measurement]:
        """Measure every solid in the design."""

    @abstractmethod
    def picture(self) -> bytes:
        """Draw the design from above a corner and return a PNG file."""

    def save(self, path: Path) -> None:
        """Write the design to a file; the ending of the name chooses the kind.

        The programs may only write in a folder of their own, so the file is made
        there and then moved.

        ---
        rules: [SAVE-01, SAVE-02]
        """
        kinds = (self.design_ending, ".step")
        if path.suffix not in kinds:
            name = type(self).__name__
            raise NotSupportedError(
                f"{name} saves {' or '.join(kinds)}, not {path.name!r}."
            )
        made = self._save(path.name)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(made, path)
        except OSError as error:
            raise BackendError(f"Cannot save {path}: {error.strerror}.") from error

    @abstractmethod
    def _save(self, name: str) -> Path:
        """Write the design in a folder of the program and return where it is."""

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, *_: object) -> None:
        self.stop()
