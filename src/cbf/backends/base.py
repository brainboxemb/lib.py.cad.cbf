"""What every backend offers.

---
architecture: [ARCH-BACKEND-01]
complexity: medium
reason: The data that every backend exchanges stands beside what every backend does.
"""

import shutil
import warnings
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar, Self

from cbf import ir
from cbf.backends.plan import (
    Drilled,
    Finished,
    Halved,
    Hollow,
    Layout,
    Operation,
    Part,
    Placed,
    Placement,
    Tilted,
    arrange,
)
from cbf.backends.units import millimeters_in, scale
from cbf.errors import (
    BackendError,
    NotSupportedError,
    SeparatePiecesWarning,
)
from cbf.ir.values import UNKNOWN_SOURCE, Source, Vector


@dataclass(frozen=True)
class Change:
    """What a feature does to a body that was there already."""

    operation: Operation
    body: str


@dataclass(frozen=True)
class PlainCut:
    """A cut with one basic shape, in a row of such cuts in the same body.

    When one splits the body, a next one would miss a piece. Then the builder makes a
    body of that shape and of the next ones, and cuts with all of them at the last.

    ---
    architecture: [ARCH-CUT-01]
    """

    body: str
    is_last: bool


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
    shape: Placed | None = field(default=None, compare=False)
    """The basic shape that this command makes, so that a backend can remember it."""
    layout: Layout | None = field(default=None, compare=False)
    """The places of the copies that this command makes, to find their faces again."""
    segment: str | None = field(default=None, compare=False)
    """The name that the author gave to the segment that this command draws."""
    draws: int | None = field(default=None, compare=False)
    """The number of the 2D shape on the sketch that this command draws."""
    repeats: tuple[int, ...] = field(default=(), compare=False)
    """The numbers of the 2D shapes that this command repeats on the sketch. The curves
    that those have are filled in just before it runs."""
    finish: Finished | None = field(default=None, compare=False)
    """For a fillet or a chamfer: which edges to find just before it runs. Until then,
    `edges` holds what the author wrote."""
    changes: "Change | None" = field(default=None, compare=False)
    """For a pattern of features: what it does to which body."""
    cuts: PlainCut | None = field(default=None, compare=False)
    """For a cut that is a step of its own: what it cuts, and whether others follow."""
    drilled: Drilled | None = field(default=None, compare=False)
    """For a hole: where it must start, to check that just before it runs."""

    hollow: Hollow | None = field(default=None, compare=False)
    """For a shell: which faces to find just before it runs, and to take away."""
    tilted: Tilted | None = field(default=None, compare=False)
    """For a draft: which faces to find just before it runs, and to tilt."""

    numbers: dict[str, Any] | None = field(default=None, compare=False)
    """The params with the numbers of this moment, where they hold formulas as text."""

    halved: Halved | None = field(default=None, compare=False)
    """For a split: which side to keep."""

    @property
    def place(self) -> str:
        """The line in the model, to put before a message."""
        is_known = self.source not in (None, UNKNOWN_SOURCE)
        return f"{self.source}: " if is_known else ""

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
    """What the CAD program reports about one solid, in the unit of the backend."""

    volume: float
    minimum: Vector
    maximum: Vector
    mass: float | None = None
    """In grams, whatever the unit is. Nothing without a material."""


PICTURE_SIZE = (800, 600)
NOTHING_LEFT = "Nothing is left of a solid that is used in another operation."
NOT_NEW = (
    "The open design {!r} is not new. CBF does not replace it; open a new design first."
)
CUTS_NOTHING = "This extrude with through_all=True does not cut anything away."
FIRST_MISSES = (
    "The first shape of this pattern does not touch the solid. A pattern repeats what "
    "that one does, so begin at a place where it does something."
)
SPLITS_NOTHING = (
    "This plane does not go through the solid, so there is nothing to split."
)
SAVE_IT_YOURSELF = "Save the design with the session that you gave."


class Backend(ABC):
    """Translate a model and run the commands in one CAD program.

    Translating needs no CAD program. The other methods need a started one: use
    the backend in a with block, or let Forge do that.
    """

    design_ending: ClassVar[str]
    """The ending of the design files of this program."""

    def __init__(self, units: str = "mm") -> None:
        """Remember what the numbers in a model mean.

        ---
        rules: [UNITS-01, UNITS-02]
        architecture: [ARCH-UNITS-01]
        """
        self.units = units
        self._factor = millimeters_in(units)

    def plan(self, node: ir.Node) -> Part | Placement:
        """Place every shape of a model, in millimeters."""
        return arrange(scale(node, self._factor))

    def measurement(
        self, volume: float, low: Vector, high: Vector, density: float | None
    ) -> Measurement:
        """Turn what a program measured in millimeters into our own unit.

        ---
        rules: [COMPONENT-09]
        """
        return Measurement(
            volume / self._factor**3,
            tuple(value / self._factor for value in low),
            tuple(value / self._factor for value in high),
            None if density is None else volume / 1000 * density,
        )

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
        """Throw the design away and go on with an empty one.

        ---
        rules: [BUILD-04]
        probes: [PROBE-CLEAR-01, PROBE-CLEAR-02]
        """

    @abstractmethod
    def send(self, commands: list[Command]) -> None:
        """Run all commands of one model in the empty design, and show it in our unit.

        Raises BackendError when a command fails.
        """

    @abstractmethod
    def measure(self) -> list[Measurement]:
        """Measure every solid in the design, at every place where it is."""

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
