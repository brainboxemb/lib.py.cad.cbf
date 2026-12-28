"""What every backend offers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Protocol, Self

from cbf import ir
from cbf.ir.values import Vector


@dataclass(frozen=True)
class Command:
    """One command for a CAD program, as plain data."""

    name: str
    params: dict[str, Any]
    reason: str | None = field(default=None, compare=False)
    """Why this command is needed, when a shape could not be placed directly."""
    one_body: bool = field(default=False, compare=False)
    """Whether later commands need the result to be exactly one body."""


@dataclass(frozen=True)
class Measurement:
    """What the CAD program reports about one solid."""

    volume: float
    minimum: Vector
    maximum: Vector


class Model(Protocol):
    """Anything that holds a model tree, such as a frontend shape."""

    node: ir.Node


SPLIT_TOOL = (
    "A shape that is cut away must be exactly one solid, but it became {count}."
)


class Backend(ABC):
    """Translate a model and build it in one CAD program.

    Translating needs no CAD program. Use the backend as a context manager to
    build and measure:

        with SolidCraft() as cad:
            cad.build(model)
            print(cad.measure())
    """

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
    def send(self, commands: list[Command]) -> None:
        """Run the commands in order; raise BackendError when one fails."""

    @abstractmethod
    def measure(self) -> list[Measurement]:
        """Measure every solid in the design."""

    def build(self, model: Model) -> None:
        """Translate the whole model first, then run it."""
        self.send(self.translate(model.node))

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, *_: object) -> None:
        self.stop()
