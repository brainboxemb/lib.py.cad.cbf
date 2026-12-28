"""Decide where every shape goes before a command is written.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01]
"""

from dataclasses import dataclass

from cbf import ir
from cbf.backends.frame import Frame
from cbf.errors import NotSupportedError

type Solid = ir.Box | ir.Cylinder


@dataclass(frozen=True)
class Placed:
    """One basic shape with its final position."""

    solid: Solid
    frame: Frame


@dataclass(frozen=True)
class PlacedCut:
    """A placed shape and everything that is cut from it, in one go.

    A cut can split a solid. A second cut would then find only one of the
    pieces, so all tools of one base belong to a single cut.
    """

    base: Placed
    tools: tuple["Part", ...]


type Part = Placed | PlacedCut


def place(node: ir.Node, frame: Frame | None = None) -> Part:
    """Push every move and rotation down to the basic shapes.

    Moving a cut is the same as moving all of its parts, so no separate move
    is left in the result.
    """
    frame = frame or Frame()
    match node:
        case ir.Move(child, offset):
            return place(child, frame.moved(offset))
        case ir.Rotate(child, angles, pivot):
            return place(child, frame.rotated(angles, pivot))
        case ir.Cut(base, tool):
            placed = place(base, frame)
            tools = (place(tool, frame),)
            if isinstance(placed, PlacedCut):
                return PlacedCut(placed.base, placed.tools + tools)
            return PlacedCut(placed, tools)
        case ir.Box() | ir.Cylinder():
            return Placed(node, frame)
    raise NotSupportedError(f"No placement for {type(node).__name__}.")
