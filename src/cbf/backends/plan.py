"""Decide where every shape goes and what is combined at once.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01]
"""

from dataclasses import dataclass, field
from typing import Literal

from cbf import ir
from cbf.backends.frame import Frame
from cbf.errors import NotSupportedError
from cbf.ir import Source

type Operation = Literal["join", "cut", "intersect"]


@dataclass(frozen=True)
class Placed:
    """One basic shape with its final position."""

    solid: ir.Basic
    frame: Frame


@dataclass(frozen=True)
class Combined:
    """A base and all tools that work on it in one go.

    The tools count as one shape: a cut removes all of them, and an intersection
    keeps what the base shares with any of them.
    """

    operation: Operation
    base: "Part"
    tools: tuple["Part", ...]
    source: Source | None = field(default=None, compare=False)
    """The line in the model, for a cut or an intersection."""


type Part = Placed | Combined


def place(node: ir.Node, frame: Frame | None = None) -> Part:
    """Push every move and rotation down to the basic shapes.

    Moving a combined shape is the same as moving all of its parts, so no
    separate move is left in the result.
    """
    frame = frame or Frame()
    match node:
        case ir.Move(child, offset):
            return place(child, frame.moved(offset))
        case ir.Rotate(child, angles, pivot):
            return place(child, frame.rotated(angles, pivot))
        case ir.Join(first, second):
            return _combine("join", place(first, frame), place(second, frame))
        case ir.Cut(base, tool, source):
            return _combine("cut", place(base, frame), place(tool, frame), source)
        case ir.Intersect(first, second, source):
            return Combined(
                "intersect", place(first, frame), _pieces(place(second, frame)), source
            )
        case ir.Basic():
            return Placed(node, frame)
    raise NotSupportedError(f"No placement for {type(node).__name__}.")


def _combine(
    operation: Operation, base: Part, tool: Part, source: Source | None = None
) -> Combined:
    """Add a tool; a join or cut continues an earlier one of the same kind."""
    tools = _pieces(tool)
    if isinstance(base, Combined) and base.operation == operation:
        return Combined(operation, base.base, base.tools + tools, source)
    return Combined(operation, base, tools, source)


def _pieces(tool: Part) -> tuple[Part, ...]:
    """Use the shapes of a joined tool directly, because tools count as one."""
    if isinstance(tool, Combined) and tool.operation == "join":
        return (tool.base, *tool.tools)
    return (tool,)
