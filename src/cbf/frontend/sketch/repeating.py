"""What a pattern on a sketch can repeat: only what a CAD program does itself there.

---
architecture: [ARCH-PATTERN-01]
rules: [SKETCH-05]
probes: [PROBE-PATTERN-03, PROBE-PATTERN-04]
"""

import math

from cbf import ir
from cbf.errors import InvalidModelError

_MOST_COPIES = 500
"""A CAD program does not repeat a shape more often than this on a sketch."""

_INSTEAD = "Extrude the shape first, and repeat that solid."


def check_pattern(node: ir.Pattern) -> None:
    """Refuse a pattern that a CAD program cannot make on a sketch."""
    layout = node.layout
    if not layout.is_flat:
        raise InvalidModelError(
            "A layout on a sketch goes along x and y, or around Z. It cannot leave the "
            "sketch."
        )
    if layout.skip:
        raise InvalidModelError(
            "skip only works for a solid, because a CAD program cannot leave out "
            f"places on a sketch. {_INSTEAD}"
        )
    if isinstance(layout, ir.Ring):
        copies = layout.count
    else:
        copies = math.prod(way.count for way in layout.ways)
    if copies > _MOST_COPIES:
        raise InvalidModelError(
            f"A pattern on a sketch has at most {_MOST_COPIES} copies, got {copies}. "
            f"{_INSTEAD}"
        )
    _check_shape(node.child)


def check_mirror(node: ir.Node) -> None:
    """Refuse the image of a text, because a CAD program fills the holes in its letters.

    ---
    architecture: [ARCH-TEXT-01]
    rules: [TEXT-03]
    probes: [PROBE-TEXT-01]
    """
    match node:
        case ir.Text():
            raise InvalidModelError(
                "A text on a sketch has no mirror image, because not every CAD program "
                "keeps the holes in its letters. Extrude the text first, and mirror "
                "that solid."
            )
        case (
            ir.Join(first=first, second=second)
            | ir.Cut(base=first, tool=second)
            | ir.Intersect(first=first, second=second)
        ):
            check_mirror(first)
            check_mirror(second)
        case ir.Move(child=child) | ir.Rotate(child=child) | ir.Mirror(child=child):
            check_mirror(child)
        case ir.Pattern(child=child):
            check_mirror(child)


def _check_shape(node: ir.Node) -> None:
    match node:
        case ir.Pattern():
            raise InvalidModelError(
                "A pattern on a sketch cannot be repeated again, because not every CAD "
                f"program can do that. {_INSTEAD}"
            )
        case ir.Cut() | ir.Intersect():
            raise InvalidModelError(
                "A pattern on a sketch cannot repeat a shape that was made with - or "
                f"&. {_INSTEAD}"
            )
        case ir.Join(first=first, second=second):
            _check_shape(first)
            _check_shape(second)
        case ir.Move(child=child) | ir.Rotate(child=child) | ir.Mirror(child=child):
            _check_shape(child)
