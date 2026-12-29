"""Remember which curves the CAD program drew for the shapes on a sketch.

---
architecture: [ARCH-PATTERN-01, ARCH-EDGE-01]
probes: [PROBE-PATTERN-03, PROBE-PATTERN-04]
"""

from itertools import cycle

from cbf.backends.base import Command


class Curves:
    """The curves of one sketch, under the ids that the program gave them."""

    def __init__(self) -> None:
        self.segments: dict[str, str] = {}
        """The names that the author gave, by the id of the curve."""
        self._shapes: dict[int, list[str]] = {}
        """The curves by the number of the shape."""
        self._count = 0

    @property
    def count(self) -> int:
        """How many curves are known until now."""
        return self._count

    def of(self, shapes: tuple[int, ...]) -> list[str]:
        """Return all curves of these shapes."""
        return [curve for shape in shapes for curve in self._shapes.get(shape, [])]

    def add(self, command: Command, made: list[str]) -> None:
        """Remember what one command drew."""
        if command.segment:
            (curve,) = made
            self.segments[curve] = command.segment
        self._count += len(made)
        if command.draws is not None:
            self._shapes.setdefault(command.draws, []).extend(made)

    def add_copies(self, curves: list[str], made: list[str]) -> None:
        """Give the copies of a segment the same name.

        Both programs make the copies in the order in which the first curves were drawn,
        again and again for every place.
        """
        self._count += len(made)
        for curve, copy in zip(cycle(curves), made, strict=False):
            if name := self.segments.get(curve):
                self.segments[copy] = name
