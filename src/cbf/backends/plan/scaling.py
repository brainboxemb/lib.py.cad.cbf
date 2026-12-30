"""Decide how a program scales a solid that is moved and turned afterwards.

---
architecture: [ARCH-SCALE-01, ARCH-PLAN-01]
"""

from dataclasses import replace
from typing import Any

from cbf import ir
from cbf.backends.plan.parts import (
    ChosenFace,
    Combined,
    Drilled,
    Finished,
    Halved,
    Hollow,
    Mirrored,
    Opened,
    Patterned,
    Placed,
    PlacedEdges,
    Scaled,
    Stretch,
    Tilted,
)
from cbf.ir import Frame

_HOLDS_SHAPES = (
    ChosenFace
    | Combined
    | Drilled
    | Finished
    | Halved
    | Hollow
    | Mirrored
    | Opened
    | Patterned
    | PlacedEdges
    | Scaled
    | Tilted
)


def stretch(node: ir.Scale, frame: Frame) -> tuple[Frame, Stretch]:
    """Return where the solid is made, and how it is scaled there.

    A program scales along the axes of the world. So a solid that is turned later is
    made straight and turned afterwards, unless the turn makes no difference.
    """
    factors, rows = node.factors, frame.rotation
    if len(set(factors)) == 1:
        return frame, Stretch(factors, frame.point(node.pivot))
    if all(number in (-1, 0, 1) for row in rows for number in row):
        x, y, z = (
            sum(
                abs(number) * factor
                for number, factor in zip(row, factors, strict=True)
            )
            for row in rows
        )
        return frame, Stretch((x, y, z), frame.point(node.pivot))
    return Frame(), Stretch(factors, node.pivot, frame)


def after(value: Any, how: Stretch) -> Any:
    """Remember in every shape of a part that it is scaled after it was made.

    Otherwise a shape and its scaled copy in one solid would be the same shape.
    """
    if isinstance(value, Placed):
        return replace(value, later=(*value.later, how))
    if isinstance(value, tuple):
        return tuple(after(item, how) for item in value)
    if isinstance(value, _HOLDS_SHAPES):
        changed = {name: after(item, how) for name, item in vars(value).items()}
        return replace(value, **changed)
    return value
