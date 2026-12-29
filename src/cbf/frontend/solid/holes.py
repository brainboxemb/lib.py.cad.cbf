"""What an author can say about a hole.

---
architecture: [ARCH-HOLE-01]
"""

from collections.abc import Sequence
from numbers import Real

from cbf import ir
from cbf.errors import InvalidModelError


class Countersink:
    """A cone at the start of a hole, for a screw with a flat head.

    ---
    api: [API-COUNTERSINK]
    """

    def __init__(self, d: float, *, angle: float = 90) -> None:
        self.node = ir.Countersink(d, angle)


class Counterbore:
    """A wider start of a hole with a flat bottom, for the head of a bolt.

    ---
    api: [API-COUNTERBORE]
    """

    def __init__(self, d: float, *, depth: float) -> None:
        self.node = ir.Counterbore(d, depth)


class DrillPoint:
    """The point of a drill at the bottom of a hole.

    ---
    api: [API-DRILL-POINT]
    """

    def __init__(self, angle: float = 118) -> None:
        self.node = ir.DrillPoint(angle)


class Thread:
    """The thread in a tapped hole, in place of the diameter.

    ---
    api: [API-THREAD]
    """

    def __init__(self, name: str, *, modeled: bool = False) -> None:
        self.node = ir.Thread(name, modeled)


type Point = tuple[float, float]


def points_of(at: Point | Sequence[Point]) -> tuple[Point, ...]:
    """Return the places of the holes; an author may give only one."""
    if not isinstance(at, Sequence):
        raise InvalidModelError(
            f"at must be a point, as in (10, 5), or a list of points, got {at!r}."
        )
    return (at,) if at and isinstance(at[0], Real) else tuple(at)


def head_of(head: Countersink | Counterbore | None) -> ir.Head | None:
    """Return the start of the hole for the tree."""
    if head is None:
        return None
    if not isinstance(head, Countersink | Counterbore):
        raise InvalidModelError(
            f"head must be a Countersink or a Counterbore, got {head!r}."
        )
    return head.node


def bottom_of(bottom: DrillPoint | None) -> ir.DrillPoint | None:
    """Return the end of the hole for the tree."""
    if bottom is None:
        return None
    if not isinstance(bottom, DrillPoint):
        raise InvalidModelError(
            f"bottom must be a DrillPoint, as in DrillPoint(135), got {bottom!r}."
        )
    return bottom.node


def thread_of(thread: Thread | None, d: float | None) -> ir.Thread | None:
    """Return the thread for the tree; a hole has either that or a diameter."""
    if thread is not None and not isinstance(thread, Thread):
        raise InvalidModelError(
            f'A hole needs d=5 or a Thread, as in Thread("M6"), got {thread!r}.'
        )
    if (thread is None) == (d is None):
        raise InvalidModelError(
            'A hole needs either d or a Thread, as in Thread("M6").'
        )
    return thread.node if thread else None
